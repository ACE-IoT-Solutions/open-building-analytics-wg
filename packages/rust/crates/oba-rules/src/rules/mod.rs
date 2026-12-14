//! Handwritten predicates; metadata is compiled independently from cards.
/// G36 multi-zone AHU predicates.
pub mod g36 {
    /// Multi-zone variable-air-volume AHU conditions.
    pub mod mzvav {
        pub mod fc01;
        pub mod fc02;
        pub mod fc03;
        pub mod fc04;
        pub mod fc05;
        pub mod fc06;
        pub mod fc07;
        pub mod fc08;
        pub mod fc09;
        pub mod fc10;
        pub mod fc11;
        pub mod fc12;
        pub mod fc13;
        pub mod fc14;
        pub mod fc15;
    }
}
/// Normalized sensor flatline screening.
pub mod flatline;
