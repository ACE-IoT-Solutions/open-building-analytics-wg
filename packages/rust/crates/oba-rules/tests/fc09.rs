use oba_rules::rules::g36::mzvav::fc09::predicate;
#[test]
fn strict_boundary_local_shared_allowance_and_positive_fan_sign_are_literal() {
    assert!(!predicate(21., 20., 1., 1., 1.));
    assert!(predicate(21.5, 20., 1., 1., 1.));
    assert!(predicate(22., 20., 1., 1., 1.));
    assert!(!predicate(22., 20., 3., 1., 1.));
    assert!(!predicate(22., 20., 1., 0., 1.));
    assert!(!predicate(22., 20., 1., 1., 3.));
}
