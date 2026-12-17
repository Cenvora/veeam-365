use std::fmt;
use std::str::FromStr;

use crate::Error;

/// A VB365 REST API version, the `vN` every request path starts with (e.g. `v8`).
#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord, Hash)]
pub struct ApiVersion {
    pub major: u16,
}

impl ApiVersion {
    pub const fn new(major: u16) -> Self {
        Self { major }
    }

    /// The newest version this build knows.
    pub fn latest() -> Self {
        *crate::generated::KNOWN_VERSIONS
            .last()
            .expect("at least one spec")
    }

    /// The path prefix requests carry, e.g. `/v8`.
    pub fn prefix(self) -> String {
        format!("/{self}")
    }
}

impl fmt::Display for ApiVersion {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "v{}", self.major)
    }
}

impl FromStr for ApiVersion {
    type Err = Error;

    /// Accepts `v8`, `V8` or `8`.
    fn from_str(s: &str) -> Result<Self, Error> {
        let t = s.trim();
        let t = t.strip_prefix(['v', 'V']).unwrap_or(t);
        t.parse()
            .map(Self::new)
            .map_err(|_| Error::Config(format!("not an API version: {s:?} (expected e.g. v8)")))
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn parses_and_displays() {
        assert_eq!("v8".parse::<ApiVersion>().unwrap(), ApiVersion::new(8));
        assert_eq!(" 7 ".parse::<ApiVersion>().unwrap(), ApiVersion::new(7));
        assert_eq!(ApiVersion::new(6).to_string(), "v6");
        assert_eq!(ApiVersion::new(8).prefix(), "/v8");
        assert!("1.3-rev1".parse::<ApiVersion>().is_err());
        assert!(ApiVersion::new(7) < ApiVersion::new(8));
    }
}
