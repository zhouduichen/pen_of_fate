use std::path::PathBuf;
use std::process::{Child, Command, Stdio};
use std::sync::Mutex;
use std::net::{TcpListener, TcpStream};
use std::io::{Read, Write};
use tauri::Manager;

struct BackendProcess(Mutex<Option<Child>>);

struct AppConfig {
    port: u16,
    token: String,
}

#[tauri::command]
fn get_backend_url(config: tauri::State<AppConfig>) -> String {
    format!("http://127.0.0.1:{}", config.port)
}

#[tauri::command]
fn get_token(config: tauri::State<AppConfig>) -> String {
    config.token.clone()
}

fn find_available_port() -> u16 {
    let listener = TcpListener::bind("127.0.0.1:0").expect("Failed to bind to find port");
    listener.local_addr().unwrap().port()
}

fn generate_token() -> String {
    use rand::Rng;
    const CHARSET: &[u8] = b"abcdef0123456789";
    let mut rng = rand::thread_rng();
    (0..32).map(|_| {
        let idx = rng.gen_range(0..CHARSET.len());
        CHARSET[idx] as char
    }).collect()
}

/// Find bundled backend executable in Tauri resources
fn find_bundled_backend() -> Option<PathBuf> {
    let exe_dir = std::env::current_exe().ok()?.parent().map(|d| d.to_path_buf())?;

    // Check next to the exe (development: src-tauri/resources/)
    let local = exe_dir.join("resources").join("pen-of-fate-backend.exe");
    if local.exists() {
        return Some(local);
    }

    // Check in the exe directory itself (some bundle configs)
    let sidecar = exe_dir.join("pen-of-fate-backend.exe");
    if sidecar.exists() {
        return Some(sidecar);
    }

    None
}

/// Find backend source directory for `python -m uvicorn` fallback
fn find_backend_source_dir() -> Option<PathBuf> {
    let exe_dir = std::env::current_exe().ok()
        .and_then(|p| p.parent().map(|d| d.to_path_buf()))
        .unwrap_or_else(|| std::env::current_dir().ok()
            .unwrap_or_else(|| PathBuf::from(".")));

    let candidates = [
        exe_dir.join("backend"),
        exe_dir.parent().map_or(PathBuf::new(), |p| p.join("backend")),
        std::env::current_dir().ok().unwrap_or_default().join("backend"),
        std::env::current_dir().ok()
            .and_then(|d| d.parent().map(|p| p.join("backend")))
            .unwrap_or_default(),
    ];

    candidates.iter().find(|d| d.join("pen_of_fate_core").exists()).cloned()
}

fn spawn_backend(port: u16, token: &str) -> Option<Child> {
    // Strategy 1: Try bundled executable
    if let Some(bundled) = find_bundled_backend() {
        println!("Found bundled backend: {:?}", bundled);
        let result = Command::new(&bundled)
            .arg(&port.to_string())
            .env("BACKEND_TOKEN", token)
            .stdout(Stdio::null())
            .stderr(Stdio::null())
            .spawn();

        match result {
            Ok(child) => {
                println!("Bundled backend started (PID {}) on port {}", child.id(), port);
                return Some(child);
            }
            Err(e) => {
                eprintln!("Failed to start bundled backend: {}", e);
            }
        }
    }

    // Strategy 2: Try `python -m uvicorn` with source
    if let Some(backend_dir) = find_backend_source_dir() {
        println!("Found backend source at: {:?}", backend_dir);
        let python_cmds = &["python", "python3", "python3.11"];

        for cmd in python_cmds {
            let result = Command::new(cmd)
                .args([
                    "-m", "uvicorn",
                    "pen_of_fate_core.main:app",
                    "--port", &port.to_string(),
                    "--host", "127.0.0.1",
                    "--log-level", "info",
                ])
                .env("BACKEND_TOKEN", token)
                .current_dir(&backend_dir)
                .stdout(Stdio::null())
                .stderr(Stdio::null())
                .spawn();

            match result {
                Ok(child) => {
                    println!("Backend started with {} (PID {}) on port {}", cmd, child.id(), port);
                    return Some(child);
                }
                Err(_) => continue,
            }
        }

        eprintln!("Failed to start Python backend. Tried: {:?}", python_cmds);
    }

    eprintln!("No backend executable or source found");
    None
}

fn check_health(port: u16) -> bool {
    let addr: std::net::SocketAddr = format!("127.0.0.1:{}", port).parse().unwrap();
    let mut stream = match TcpStream::connect_timeout(
        &addr,
        std::time::Duration::from_millis(1000),
    ) {
        Ok(s) => s,
        Err(_) => return false,
    };

    let request = format!(
        "GET /api/health HTTP/1.1\r\nHost: 127.0.0.1:{}\r\nConnection: close\r\n\r\n", port
    );

    if stream.write_all(request.as_bytes()).is_err() {
        return false;
    }

    let mut response = String::new();
    if stream.read_to_string(&mut response).is_err() {
        return false;
    }

    response.contains("200 OK") && response.contains("\"ok\"")
}

fn wait_for_backend(port: u16, max_retries: u32) -> bool {
    for _ in 0..max_retries {
        if check_health(port) {
            return true;
        }
        std::thread::sleep(std::time::Duration::from_millis(500));
    }
    false
}

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    let port = find_available_port();
    let token = generate_token();
    println!("Tauri starting backend on port {}", port);

    let child = spawn_backend(port, &token);

    if child.is_some() {
        let started = wait_for_backend(port, 20);
        if !started {
            eprintln!("Warning: Backend not responding after startup delay");
        }
    }

    tauri::Builder::default()
        .plugin(tauri_plugin_shell::init())
        .manage(AppConfig { port, token })
        .manage(BackendProcess(Mutex::new(child)))
        .invoke_handler(tauri::generate_handler![get_backend_url, get_token])
        .build(tauri::generate_context!())
        .expect("error while building tauri application")
        .run(|app_handle, event| {
            if let tauri::RunEvent::ExitRequested { .. } = event {
                if let Some(state) = app_handle.try_state::<BackendProcess>() {
                    if let Ok(mut guard) = state.0.lock() {
                        if let Some(ref mut child) = *guard {
                            let _ = child.kill();
                            let _ = child.wait();
                            println!("Backend process terminated");
                        }
                    }
                }
            }
        });
}
