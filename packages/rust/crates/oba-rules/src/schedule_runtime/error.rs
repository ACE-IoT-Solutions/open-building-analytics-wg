#[derive(Debug)]
pub struct Error {
    pub kind: String,
    pub path: String,
    pub message: String,
}
pub type Result<T> = std::result::Result<T, Error>;
impl Error {
    pub fn new(kind: &str, message: &str) -> Self {
        Self {
            kind: kind.into(),
            path: String::new(),
            message: message.into(),
        }
    }
    pub fn at(kind: &str, path: &str, message: &str) -> Self {
        Self {
            kind: kind.into(),
            path: path.into(),
            message: message.into(),
        }
    }
}
