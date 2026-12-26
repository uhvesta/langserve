// visibility-and-privacy: pub(in path), pub(super) and pub(crate) reach exactly their subtree.
pub mod top {
    pub mod mid {
        pub mod leaf {
            pub(in crate::top) fn in_top() -> u8 {
                1
            }
            pub(super) fn in_mid() -> u8 {
                2
            }
            pub(crate) fn in_crate() -> u8 {
                3
            }
            pub(self) fn in_leaf() -> u8 {
                4
            }
        }
        pub fn go() -> u8 {
            leaf::in_top() + leaf::in_mid() + leaf::in_crate()
        }
        pub fn bad() -> u8 {
            leaf::in_leaf() // ERROR private function
        }
    }
    pub fn go() -> u8 {
        mid::leaf::in_top() + mid::leaf::in_crate()
    }
    pub fn bad() -> u8 {
        mid::leaf::in_mid() // ERROR private function
    }
}
pub fn outside() -> u8 {
    top::mid::leaf::in_crate()
}
pub fn bad() -> u8 {
    top::mid::leaf::in_top() // ERROR private function
}
