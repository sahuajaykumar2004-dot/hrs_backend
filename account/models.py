from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import FileExtensionValidator


class UserManager(BaseUserManager):
    use_in_migrations = True

    def _create_user(self, email, password, **extra_fields):
        if not email:
            raise ValueError('The Email must be set')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', False)
        extra_fields.setdefault('is_superuser', False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        # Always set user_type to ADMIN for superusers
        extra_fields['user_type'] = User.UserType.ADMIN

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self._create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    class UserType(models.TextChoices):
        ADMIN = 'ADMIN', _('Administrator')
        WORK_INQUIRY = 'WORK_INQ', _('Work Inquiry')
        PLACEMENT_INQUIRY = 'PLACEMENT_INQ', _('Placement Inquiry')
        FRANCHISE_INQUIRY = 'FRANCHISE_INQ', _('Franchise Inquiry')
        SUBMIT_RESUME = 'SUBMIT_RESUME', _('Submit Resume')

    email = models.EmailField(_('email address'), unique=True)
    phone = models.CharField(_('phone number'), max_length=20, blank=True)
    address = models.TextField(_('address'), blank=True)
    profile_picture = models.ImageField(
        _('profile picture'),
        upload_to='profile_pictures/',
        blank=True,
        null=True,
    )
    user_type = models.CharField(
        _('user type'),
        max_length=20,
        choices=UserType.choices,
        default=UserType.SUBMIT_RESUME,
    )
    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    date_joined = models.DateTimeField(auto_now_add=True, editable=False)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    objects = UserManager()

    def __str__(self):
        return f"{self.email} ({self.get_user_type_display()})"


class WorkInquiryProfile(models.Model):
    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name='work_inquiry_profile')
    company_name = models.CharField(max_length=255, blank=True)
    designation = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return f"Work Inquiry - {self.user}"


class PlacementInquiryProfile(models.Model):
    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name='placement_inquiry_profile')
    job_title = models.CharField(max_length=255, blank=True)
    experience_years = models.PositiveIntegerField(default=0)
    current_city = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return f"Placement Inquiry - {self.user}"


class FranchiseInquiryProfile(models.Model):
    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name='franchise_inquiry_profile')
    preferred_location = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return f"Franchise Inquiry - {self.user}"


class ResumeProfile(models.Model):
    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name='resume_profile')
    job_position = models.CharField(max_length=255, blank=True)
    resume_file = models.FileField(upload_to='resumes/', blank=True, null=True)
    experience_years = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"Resume - {self.user}"
