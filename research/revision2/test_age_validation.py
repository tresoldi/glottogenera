"""Regression checks for missing and nonfinite age-input numbers."""
import pytest
import assess_genus_ages as ages


def test_missing_branch_is_not_a_zero_length_branch():
    root = ages.newick.loads('(absent,zero:0,positive:1);')[0]
    absent, zero, positive = root.descendants
    assert absent.length == 0.0  # Existing parser behavior that hid the defect.
    assert ages.edge_length(absent) is None
    assert ages.edge_length(zero) == 0.0
    assert ages.edge_length(positive) == 1.0


@pytest.mark.parametrize('text', ['nan', 'inf', '-inf'])
def test_nonfinite_branch_lengths_are_not_usable(text):
    node = ages.newick.loads(f'(bad:{text},valid:1);')[0].descendants[0]
    assert ages.edge_length(node) is None


@pytest.mark.parametrize('value', [None, '', 'not a number', 'nan', 'inf', '-inf'])
def test_nonfinite_or_missing_ages_are_rejected(value):
    assert ages.asfloat(value) is None
