from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    UserProfileViewSet, CategoryViewSet, PetViewSet,
    FavoriteViewSet, PaymentViewSet, ComplaintViewSet,
    TermsAndConditionsViewSet, AdminNotificationViewSet
)
from .auth_views import RegisterView, LoginView
from rest_framework_simplejwt.views import TokenRefreshView

router = DefaultRouter()
router.register('userprofiles', UserProfileViewSet)
router.register('categories', CategoryViewSet)
router.register('pets', PetViewSet)
router.register('favorites', FavoriteViewSet)  # ✅ now works fine
router.register('payments', PaymentViewSet)
router.register('complaints', ComplaintViewSet)
router.register('terms', TermsAndConditionsViewSet)
router.register('notifications', AdminNotificationViewSet)

urlpatterns = [
    path('api/register/', RegisterView.as_view(), name='register'),
    path('api/login/', LoginView.as_view(), name='login'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/userprofiles/switch-role/', UserProfileViewSet.as_view({'post': 'switch_role'})),
    path('api/', include(router.urls)),
]
