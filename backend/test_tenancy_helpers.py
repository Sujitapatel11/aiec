"""Shared fixtures for tests that exercise tenant-scoped API endpoints."""

from api.models import Consultancy, ConsultancyMembership, get_default_consultancy


def attach_test_membership(user, role=None):
    """Give a test user an explicit membership in the bootstrap AIEC tenant."""
    if not user or not user.is_authenticated:
        raise ValueError("A persisted authenticated user is required")
    consultancy = Consultancy.objects.get(pk=get_default_consultancy())
    membership_role = role or ("admin" if user.is_superuser else "staff")
    membership, _ = ConsultancyMembership.objects.get_or_create(
        consultancy=consultancy,
        user=user,
        defaults={"role": membership_role, "is_active": True},
    )
    return membership
