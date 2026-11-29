"""The pinned excerpt must be the canonical page slice: exact wording and order.

Reviewer finding: validators used to accept an excerpt whose words merely appeared somewhere on
the fetched page (unordered token overlap), so reordered, truncated or cherry-picked text could
be pinned and then drive settlement. The validator must now require exact equality with the
first MAX_EXCERPT_CHARS characters of the normalized visible text it fetched itself.
"""
import pytest
from conftest import *

PAGE = "<html><p>alpha beta gamma delta epsilon zeta eta theta iota kappa</p></html>"
CANON = "alpha beta gamma delta epsilon zeta eta theta iota kappa"


def pinned(env, body=PAGE):
    tid = env.run_to_assigned(min_sources=1)
    env.vm.mock_web("site1.org", {"status": 200, "body": body})
    env.as_(env.a2)
    env.c.submit_deliverable(tid, "x", ["https://site1.org/a"])
    return tid


def forged(excerpt, ok=True):
    return [{"url": "https://site1.org/a", "ok": ok, "excerpt": excerpt}]


def test_honest_canonical_slice_is_accepted(env):
    pinned(env)
    assert env.vm.run_validator() is True
    assert env.vm.run_validator(leader_result=forged(CANON)) is True


@pytest.mark.parametrize("excerpt", [
    "kappa iota theta eta zeta epsilon delta gamma beta alpha",        # fully reordered, same words
    "alpha beta gamma delta epsilon zeta eta theta kappa iota",        # two words swapped
    "alpha gamma epsilon eta iota",                                    # selective subset, in order
    "alpha beta gamma delta epsilon",                                  # truncated prefix
    "epsilon zeta eta theta iota kappa",                               # suffix / cherry-picked slice
    "beta gamma delta epsilon zeta eta theta iota kappa",              # first word dropped
    CANON + " alpha",                                                  # extra appended word
    "alpha  beta gamma delta epsilon zeta eta theta iota kappa",       # non-canonical whitespace
    "ALPHA beta gamma delta epsilon zeta eta theta iota kappa",        # changed case
    "",                                                                # empty excerpt for a live page
])
def test_non_canonical_excerpt_is_rejected(env, excerpt):
    pinned(env)
    assert env.vm.run_validator(leader_result=forged(excerpt)) is False


def test_excerpt_for_unreachable_page_must_be_empty(env):
    pinned(env)
    assert env.vm.run_validator(leader_result=forged(CANON, ok=False)) is False


def test_reachability_flag_must_match(env):
    pinned(env)
    assert env.vm.run_validator(leader_result=forged("", ok=False)) is False


def test_meaning_changing_composition_from_page_words_is_rejected(env):
    """The reviewer's scenario: a sentence composed only of words present on the page."""
    body = "<p>The sample says documentation use is permitted and the service is not guaranteed</p>"
    pinned(env, body)
    misleading = "The service is permitted and the sample says documentation use is not guaranteed"
    assert env.vm.run_validator(leader_result=forged(misleading)) is False


def test_cherry_picked_contiguous_sentence_is_rejected(env):
    body = "<p>Intro text about the page. The service is not for production use. Closing remarks here.</p>"
    pinned(env, body)
    assert env.vm.run_validator(leader_result=forged("The service is not for production use.")) is False


def test_only_the_slice_is_compared_not_the_whole_page(env):
    """Page changes beyond the first 1200 normalized characters must not break consensus."""
    head = "stable head " * 120                                   # well over 1200 characters
    tid = env.run_to_assigned(min_sources=1)
    env.vm.mock_web("site1.org", {"status": 200, "body": f"<p>{head} tail-version-one</p>"})
    env.as_(env.a2)
    env.c.submit_deliverable(tid, "x", ["https://site1.org/a"])
    assert len(env.c.get_task(tid)["pins"][0]["excerpt"]) == 1200
    env.vm.clear_mocks()
    env.vm.mock_web("site1.org", {"status": 200, "body": f"<p>{head} tail-version-two and more text</p>"})
    assert env.vm.run_validator() is True


def test_change_inside_the_slice_breaks_consensus(env):
    tid = pinned(env)
    env.vm.clear_mocks()
    env.vm.mock_web("site1.org", {"status": 200, "body": PAGE.replace("gamma", "gammA")})
    assert env.vm.run_validator() is False
    env.vm.clear_mocks()
    env.vm.mock_web("site1.org", {"status": 200, "body": PAGE.replace("beta gamma", "gamma beta")})
    assert env.vm.run_validator() is False


def test_markup_noise_outside_visible_text_is_ignored(env):
    """Scripts, styles and tags are not part of the canonical text, so they may differ."""
    pinned(env, "<html><script>var a=1;</script><p>alpha beta gamma delta epsilon zeta eta theta iota kappa</p></html>")
    env.vm.clear_mocks()
    env.vm.mock_web("site1.org", {"status": 200, "body":
        "<html><style>p{color:red}</style><div><p>alpha beta gamma delta epsilon zeta eta theta iota kappa</p></div></html>"})
    assert env.vm.run_validator() is True


def test_cyrillic_exact_slice_is_bound_too(env):
    tid = env.run_to_assigned(min_sources=1)
    env.vm.mock_web("site1.org", {"status": 200, "body": "<p>Привет мир это страница про блокчейн и контракты</p>"})
    env.as_(env.a2)
    env.c.submit_deliverable(tid, "x", ["https://site1.org/a"])
    assert env.vm.run_validator() is True
    swapped = "Привет мир это страница про контракты и блокчейн"
    assert env.vm.run_validator(leader_result=forged(swapped)) is False
