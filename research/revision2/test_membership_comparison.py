"""Check that stability measures membership rather than arbitrary node labels."""
import pytest
from post_review_checks import membership_changes


def test_relabelling_genus_identifiers_does_not_change_memberships():
    assert membership_changes({'a':'new1','b':'new1','c':'new2'},
                              {'a':'old1','b':'old1','c':'old2'}) == 0


def test_splitting_a_pair_changes_both_members():
    assert membership_changes({'a':'a','b':'b','c':'c'},
                              {'a':'pair','b':'pair','c':'singleton'}) == 2


def test_merging_groups_changes_every_affected_member():
    assert membership_changes({'a':'all','b':'all','c':'all'},
                              {'a':'pair','b':'pair','c':'singleton'}) == 3


def test_different_language_sets_are_not_compared_silently():
    with pytest.raises(ValueError,match='identical language sets'):
        membership_changes({'a':'x'}, {'a':'x','b':'x'})
