from django.db import models
from django.contrib.auth.models import User

# ---------- USER PROFILE ----------
class UserProfile(models.Model):
    ROLE_CHOICES = (
        ('Buyer', 'Buyer'),
        ('Seller', 'Seller'),
    )
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='Buyer')
    phone = models.CharField(max_length=15)
    profile_viewed = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.username} ({self.role})"


# ---------- CATEGORY ----------
class Category(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name


# ---------- PET ----------
class Pet(models.Model):
    seller = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='pets')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True)
    name = models.CharField(max_length=50)
    breed = models.CharField(max_length=100)

    # 🐾 Age fields
    age_years = models.PositiveIntegerField(default=0)
    age_months = models.PositiveIntegerField(default=0)
    age_days = models.PositiveIntegerField(default=0)

    price = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField()

    # 🖼 Main image for card display
    main_photo = models.ImageField(upload_to='pets/main/', null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    available = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} - {self.category}"

    # 🧩 Formatted age
    @property
    def formatted_age(self):
        parts = []
        if self.age_years:
            parts.append(f"{self.age_years} year{'s' if self.age_years != 1 else ''}")
        if self.age_months:
            parts.append(f"{self.age_months} month{'s' if self.age_months != 1 else ''}")
        if self.age_days:
            parts.append(f"{self.age_days} day{'s' if self.age_days != 1 else ''}")
        return " ".join(parts) if parts else "N/A"

    # 🖼 Helper to get all photo URLs (used in serializer)
    @property
    def photo_urls(self):
        images = self.images.all()
        urls = [img.image.url for img in images if img.image]
        if self.main_photo:
            urls.insert(0, self.main_photo.url)
        return urls


# ---------- PET IMAGES (Multiple per Pet) ----------
class PetImage(models.Model):
    pet = models.ForeignKey(Pet, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='pets/gallery/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Image for {self.pet.name}"


# ---------- FAVORITE ----------
class Favorite(models.Model):
    buyer = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='favorites')
    pet = models.ForeignKey(Pet, on_delete=models.CASCADE, related_name='favorited_by')
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('buyer', 'pet')
        ordering = ['-added_at']

    def __str__(self):
        return f"{self.buyer.user.username} → {self.pet.name}"


# ---------- PAYMENT ----------
class Payment(models.Model):
    buyer = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='payments')
    seller = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='sales')
    pet = models.ForeignKey(Pet, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, default='Pending')  # Pending / Successful
    payment_date = models.DateTimeField(auto_now_add=True)
    delivery_status = models.CharField(max_length=20, default='Pending')  # Pending / Delivered

    def __str__(self):
        return f"Payment {self.id} - {self.status}"


# ---------- COMPLAINT ----------
class Complaint(models.Model):
    buyer = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='complaints')
    seller = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='complaints_received')
    pet = models.ForeignKey(Pet, on_delete=models.CASCADE)
    message = models.TextField()
    admin_reply = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Complaint by {self.buyer.user.username}"


# ---------- TERMS & CONDITIONS ----------
class TermsAndConditions(models.Model):
    seller = models.ForeignKey(UserProfile, on_delete=models.CASCADE)
    accepted = models.BooleanField(default=False)
    accepted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Terms accepted by {self.seller.user.username}"


# ---------- ADMIN NOTIFICATION ----------
class AdminNotification(models.Model):
    seller = models.ForeignKey(UserProfile, on_delete=models.CASCADE)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    read_status = models.BooleanField(default=False)

    def __str__(self):
        return f"Notification to {self.seller.user.username}"
