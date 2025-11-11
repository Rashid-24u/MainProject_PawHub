from rest_framework import viewsets, permissions, filters, status
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from django_filters.rest_framework import DjangoFilterBackend
from django.core.files.storage import default_storage

from .models import (
    UserProfile, Category, Pet, PetImage,
    Favorite, Payment, Complaint,
    TermsAndConditions, AdminNotification
)
from .serializers import (
    UserProfileSerializer, CategorySerializer, PetSerializer,
    FavoriteSerializer, PaymentSerializer, ComplaintSerializer,
    TermsAndConditionsSerializer, AdminNotificationSerializer
)


# ===============================================================
# 🧍 USER PROFILE VIEWSET
# ===============================================================
class UserProfileViewSet(viewsets.ModelViewSet):
    queryset = UserProfile.objects.all()
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    @action(detail=False, methods=['post'])
    def switch_role(self, request):
        try:
            profile = UserProfile.objects.get(user=request.user)
            profile.role = "Seller" if profile.role == "Buyer" else "Buyer"
            profile.save()
            return Response({
                "message": f"Role switched to {profile.role}",
                "role": profile.role
            }, status=status.HTTP_200_OK)
        except UserProfile.DoesNotExist:
            return Response({"error": "User profile not found"}, status=status.HTTP_404_NOT_FOUND)


# ===============================================================
# 🐾 CATEGORY VIEWSET
# ===============================================================
class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]


# ===============================================================
# 🐶 PET VIEWSET (Supports Multiple Images)
# ===============================================================
class PetViewSet(viewsets.ModelViewSet):
    queryset = Pet.objects.all().order_by('-created_at')
    serializer_class = PetSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = {'category__name': ['exact', 'icontains'], 'available': ['exact']}
    search_fields = ['name', 'breed', 'description']
    ordering_fields = ['price', 'created_at']

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]

    def perform_create(self, serializer):
        user = self.request.user
        try:
            profile = UserProfile.objects.get(user=user)
        except UserProfile.DoesNotExist:
            raise PermissionDenied("User profile not found.")
        if profile.role != "Seller":
            raise PermissionDenied("Only sellers can add pets.")

        # 🟢 Get category (id or name)
        category_value = self.request.data.get('category')
        category = Category.objects.filter(id=category_value).first() or Category.objects.filter(name=category_value).first()
        if not category:
            raise PermissionDenied("Invalid category.")

        # 🖼 Handle main photo (optional)
        main_photo = self.request.FILES.get('main_photo')

        # Save Pet instance first
        pet = serializer.save(seller=profile, category=category, main_photo=main_photo)

        # 🖼 Handle multiple gallery photos
        photo_files = self.request.FILES.getlist('photos')
        for photo in photo_files:
            PetImage.objects.create(pet=pet, image=photo)

        return pet

    def perform_update(self, serializer):
        """Handles updating pet details & adding new photos."""
        instance = self.get_object()

        # Update pet main info
        main_photo = self.request.FILES.get('main_photo', None)
        pet = serializer.save(main_photo=main_photo or instance.main_photo)

        # Add new gallery photos (if any)
        new_photos = self.request.FILES.getlist('photos')
        for photo in new_photos:
            PetImage.objects.create(pet=pet, image=photo)

        return pet

    @action(detail=False, methods=['get'])
    def my(self, request):
        """Return pets belonging to the logged-in seller"""
        profile = UserProfile.objects.get(user=request.user)
        pets = Pet.objects.filter(seller=profile).order_by('-created_at')
        serializer = self.get_serializer(pets, many=True)
        return Response(serializer.data)


# ===============================================================
# 💖 FAVORITE VIEWSET
# ===============================================================
class FavoriteViewSet(viewsets.ModelViewSet):
    queryset = Favorite.objects.all()
    serializer_class = FavoriteSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        try:
            profile = UserProfile.objects.get(user=self.request.user)
            return Favorite.objects.filter(buyer=profile).select_related("pet", "buyer", "pet__seller")
        except UserProfile.DoesNotExist:
            return Favorite.objects.none()

    def perform_create(self, serializer):
        user_profile = UserProfile.objects.get(user=self.request.user)
        if user_profile.role != 'Buyer':
            raise PermissionDenied("Only buyers can add favorites.")
        pet = serializer.validated_data.get('pet')
        if Favorite.objects.filter(buyer=user_profile, pet=pet).exists():
            raise ValidationError({"error": "You’ve already added this pet to your favorites ❤️"})
        serializer.save(buyer=user_profile)


# ===============================================================
# 💳 PAYMENT VIEWSET
# ===============================================================
class PaymentViewSet(viewsets.ModelViewSet):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    permission_classes = [permissions.IsAuthenticated]


# ===============================================================
# ⚠️ COMPLAINT VIEWSET
# ===============================================================
class ComplaintViewSet(viewsets.ModelViewSet):
    queryset = Complaint.objects.all()
    serializer_class = ComplaintSerializer
    permission_classes = [permissions.IsAuthenticated]


# ===============================================================
# 📜 TERMS & CONDITIONS VIEWSET
# ===============================================================
class TermsAndConditionsViewSet(viewsets.ModelViewSet):
    queryset = TermsAndConditions.objects.all()
    serializer_class = TermsAndConditionsSerializer
    permission_classes = [permissions.IsAuthenticated]


# ===============================================================
# 🔔 ADMIN NOTIFICATION VIEWSET
# ===============================================================
class AdminNotificationViewSet(viewsets.ModelViewSet):
    queryset = AdminNotification.objects.all()
    serializer_class = AdminNotificationSerializer
    permission_classes = [permissions.IsAuthenticated]
