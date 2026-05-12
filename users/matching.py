"""
Skill-based matching engine for Swaply.

Scoring formula per candidate:
  score = (direct_match * 0.60)
        + (category_affinity * 0.25)
        + (collaborative_boost * 0.10)
        + (reputation_bonus * 0.05)

All sub-scores are normalised to [0, 1] before weighting.
"""
from django.db.models import Avg, Q


def _jaccard(set_a, set_b):
    """Jaccard similarity between two sets. Returns 0 if both empty."""
    if not set_a and not set_b:
        return 0.0
    union = set_a | set_b
    return len(set_a & set_b) / len(union)


def _category_affinity(me_wanted_cats, me_offered_cats,
                        them_offered_cats, them_wanted_cats):
    """
    Partial credit when categories overlap even if exact skills don't.
    """
    fwd = _jaccard(me_wanted_cats, them_offered_cats)   # I want what they offer (category level)
    rev = _jaccard(me_offered_cats, them_wanted_cats)   # They want what I offer (category level)
    return (fwd + rev) / 2


def _collaborative_boost(me, candidate, all_users):
    """
    Lightweight collaborative signal:
    Find users who completed swaps with `me` and check how similar
    their skill profile is to `candidate`.  Returns a value in [0, 1].
    """
    from swaps.models import SwapRequest

    # Users who successfully swapped with me
    completed_partners = set(
        SwapRequest.objects.filter(
            Q(sender=me) | Q(receiver=me),
            status=SwapRequest.Status.COMPLETED
        ).values_list('sender_id', 'receiver_id')
        .distinct()
    )
    partner_ids = {uid for pair in completed_partners for uid in pair} - {me.id}

    if not partner_ids:
        return 0.0

    # Skills offered by those partners
    partner_offered = set(
        all_users.filter(id__in=partner_ids)
        .values_list('skills_offered__id', flat=True)
    ) - {None}

    candidate_offered = set(
        s.id for s in candidate.skills_offered.all()
    )

    return _jaccard(partner_offered, candidate_offered)


def compute_matches(me, limit=20):
    """
    Return a queryset-like list of (user, score) tuples sorted by score desc,
    excluding `me` and users already in a pending/accepted swap with `me`.
    """
    from django.contrib.auth import get_user_model
    from swaps.models import SwapRequest

    User = get_user_model()

    # Users already in an active relationship with me
    active_swap_user_ids = set(
        SwapRequest.objects.filter(
            Q(sender=me) | Q(receiver=me),
            status__in=[SwapRequest.Status.PENDING, SwapRequest.Status.ACCEPTED]
        ).values_list('sender_id', 'receiver_id')
        .distinct()
    )
    excluded_ids = {uid for pair in active_swap_user_ids for uid in pair} | {me.id}

    all_users = User.objects.prefetch_related(
        'skills_offered', 'skills_wanted', 'reviews_received'
    ).exclude(id__in=excluded_ids)

    # My skill sets
    me_offered_ids  = set(me.skills_offered.values_list('id', flat=True))
    me_wanted_ids   = set(me.skills_wanted.values_list('id', flat=True))
    me_offered_cats = set(me.skills_offered.values_list('category', flat=True))
    me_wanted_cats  = set(me.skills_wanted.values_list('category', flat=True))

    results = []

    for candidate in all_users:
        them_offered_ids  = set(candidate.skills_offered.values_list('id', flat=True))
        them_wanted_ids   = set(candidate.skills_wanted.values_list('id', flat=True))
        them_offered_cats = set(candidate.skills_offered.values_list('category', flat=True))
        them_wanted_cats  = set(candidate.skills_wanted.values_list('category', flat=True))

        # Skip users with no skills at all
        if not them_offered_ids and not them_wanted_ids:
            continue

        # 1. Direct match: I want what they offer + they want what I offer
        fwd = _jaccard(me_wanted_ids, them_offered_ids)
        rev = _jaccard(me_offered_ids, them_wanted_ids)
        direct = (fwd + rev) / 2

        # 2. Category affinity
        cat = _category_affinity(
            me_wanted_cats, me_offered_cats,
            them_offered_cats, them_wanted_cats
        )

        # 3. Collaborative boost
        collab = _collaborative_boost(me, candidate, all_users)

        # 4. Reputation bonus (avg rating / 5, or 0 if no reviews)
        avg = candidate.reviews_received.aggregate(a=Avg('rating'))['a']
        rep = (avg / 5.0) if avg else 0.0

        score = (direct * 0.60) + (cat * 0.25) + (collab * 0.10) + (rep * 0.05)

        if score > 0:
            results.append((candidate, round(score, 4)))

    results.sort(key=lambda x: x[1], reverse=True)
    return results[:limit]
