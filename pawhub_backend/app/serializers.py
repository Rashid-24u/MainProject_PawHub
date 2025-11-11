from rest_framework import serializers
from django.contrib.auth.models import User
from .models import (
    UserProfile, Category, Pet, PetImage,
    Favorite, Payment, Complaint,
    TermsAndConditions, AdminNotification
)


# ---------- USER ----------
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']


# ---------- USER PROFILE ----------
class UserProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = UserProfile
        fields = ['id', 'user', 'role', 'phone', 'profile_viewed']


# ---------- CATEGORY ----------
class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name']


# ---------- PET IMAGE ----------
class PetImageSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = PetImage
        fields = ['id', 'image_url']

    def get_image_url(self, obj):
        request = self.context.get('request')
        if obj.image and hasattr(obj.image, 'url'):
            return request.build_absolute_uri(obj.image.url) if request else obj.image.url
        return None


# ---------- PET ----------
class PetSerializer(serializers.ModelSerializer):
    seller = serializers.PrimaryKeyRelatedField(read_only=True)
    category = serializers.PrimaryKeyRelatedField(queryset=Category.objects.all())

    # 🧩 Linked (Read-only) info fields
    category_name = serializers.CharField(source='category.name', read_only=True)
    seller_username = serializers.CharField(source='seller.user.username', read_only=True)
    seller_email = serializers.EmailField(source='seller.user.email', read_only=True)
    seller_phone = serializers.CharField(source='seller.phone', read_only=True)

    # 🐾 Photos & computed fields
    photos = serializers.SerializerMethodField()
    formatted_age = serializers.CharField(read_only=True)

    class Meta:
        model = Pet
        fields = [
            'id',
            'seller', 'seller_username', 'seller_email', 'seller_phone',
            'category', 'category_name',
            'name', 'breed',
            'age_years', 'age_months', 'age_days', 'formatted_age',
            'price', 'description',
            'main_photo',  # ✅ Add main image field
            'photos', 'available', 'created_at',
        ]

    def get_photos(self, obj):
        """
        Combine main photo and gallery photos into a single list.
        Handles both new format (main_photo + PetImage) and legacy data.
        """
        request = self.context.get('request')
        photos = []

        # Helper to build absolute URL
        def build_url(url):
            if not url:
                return None
            if request:
                return request.build_absolute_uri(url)
            # Fallback for relative URLs
            if url.startswith('/'):
                return f"http://127.0.0.1:8000{url}"
            return url

        # Add main photo (if exists) - new format
        if obj.main_photo and hasattr(obj.main_photo, 'url'):
            try:
                url = obj.main_photo.url
                photos.append(build_url(url))
            except (ValueError, AttributeError):
                pass

        # Add gallery photos - new format
        try:
            for image in obj.images.all().order_by('uploaded_at'):
                if image.image and hasattr(image.image, 'url'):
                    try:
                        url = image.image.url
                        photos.append(build_url(url))
                    except (ValueError, AttributeError):
                        pass
        except AttributeError:
            # If images relationship doesn't exist, skip
            pass

        # Remove any None values and return
        return [p for p in photos if p]


# ---------- FAVORITE ----------
class FavoriteSerializer(serializers.ModelSerializer):
    pet_details = PetSerializer(source='pet', read_only=True)

    class Meta:
        model = Favorite
        fields = ['id', 'pet', 'pet_details', 'buyer', 'added_at']
        read_only_fields = ['buyer', 'added_at']


# ---------- PAYMENT ----------
class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = '__all__'


# ---------- COMPLAINT ----------
class ComplaintSerializer(serializers.ModelSerializer):
    class Meta:
        model = Complaint
        fields = '__all__'


# ---------- TERMS & CONDITIONS ----------
class TermsAndConditionsSerializer(serializers.ModelSerializer):
    class Meta:
        model = TermsAndConditions
        fields = '__all__'


# ---------- ADMIN NOTIFICATION ----------
class AdminNotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdminNotification
        fields = '__all__'
