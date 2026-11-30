from django.db.models import Q
from .models import SupportRequest

def requests_for_user(user, *, edit=False):
    if not user.is_authenticated:
        return SupportRequest.objects.none()
    items = SupportRequest.objects.select_related("category", "owner")
    if user.is_superuser:
        return items
    grant = Q(grants__user=user)
    if edit:
        grant &= Q(grants__can_edit=True)
    return items.filter(Q(owner=user) | grant).distinct()

def get_request_for_user(pk, user, *, edit=False):
    return requests_for_user(user, edit=edit).filter(pk=pk).first()
