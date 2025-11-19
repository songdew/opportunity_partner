from django.conf import settings
from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.core.validators import RegexValidator
from django.db import models
from django.contrib.auth.models import AbstractUser, PermissionsMixin
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _
from django.contrib.contenttypes.models import ContentType
from django.contrib.auth.models import Permission, Group
from django.apps import apps

from Opportunities.utils import validate_image_file_extension, user_cover_directory_path, user_profile_directory_path
from .managers import CustomUserManager


def get_opportunity_model():
    return apps.get_model('opportunities', 'Opportunity')


class PartnerUser(AbstractUser):
    username = None
    first_name = None
    last_name = None

    name = models.CharField(_("name"), max_length=255)
    email = models.EmailField(_("email address"), unique=True)
    is_partner = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=True)

    groups = models.ManyToManyField(
        'auth.Group',
        related_name='partneruser_set',
        blank=True,
        help_text='The groups this user belongs to.',
        verbose_name='groups',
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        related_name='partneruser_set',
        blank=True,
        help_text='Specific permissions for this user.',
        verbose_name='user permissions',
    )


    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    objects = CustomUserManager()

    def __str__(self):
        return self.email

    def save(self, *args, **kwargs) -> None:
        super().save(*args, **kwargs)
        if self.is_partner:
            partners_group, created = Group.objects.get_or_create(name='Partners')
            if created:
                Opportunity = get_opportunity_model()
                opportunity_content_type = ContentType.objects.get_for_model(Opportunity)
                permissions = Permission.objects.filter(content_type=opportunity_content_type)
                partners_group.permissions.add(*permissions)
            if not self.groups.filter(name='Partners').exists():
                self.groups.add(partners_group)


#########################################################################################################################

class SongdewUserManager(BaseUserManager):
    def create_user(self, email, username, password=None):
        """
        Creates and saves a User with the given email, username and password.
        """
        if not email:
            raise ValueError('Users must have an email address')

        user = self.model(
            email=self.normalize_email(email),
            username=username,
        )

        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, username, password):
        """
        Creates and saves a superuser with the given email, date of
        birth and password.
        """
        user = self.create_user(email,
                                password=password,
                                username=username
                                )
        user.is_superuser = True
        user.is_staff = True
        user.save(using=self._db)
        return user


# def get_queryset(self):
#        return super().get_queryset().filter(status=True)


class User(AbstractBaseUser, PermissionsMixin):
    alphanumeric = RegexValidator(r'^[0-9a-zA-Z]*$', 'Only alphanumeric characters are allowed.')
    username = models.CharField(max_length=255, unique=True, blank=False,
                                help_text=_('Required. 150 characters or fewer. Letters, digits and @/./+/-/_ only.'),
                                validators=[alphanumeric],
                                error_messages={'unique': _("A user with that username already exists."), }, )
    slug_username = models.SlugField()
    email = models.EmailField(unique=True, null=True)
    password = models.CharField(max_length=255)
    phone_number_regex = RegexValidator(regex='^((\+91|91|0)[\- ]{0,1})?[456789]\d{9}$',
                                        message='Please Enter 10/11 digit mobile number or landline as 0<std code><phone number>',
                                        code='invalid_mobile')
    mobile = models.CharField(max_length=14, null=True, validators=[phone_number_regex])
    # is_type = models.CharField(max_length=100, choices=USERS, null=False, blank=False)
    band_name = models.CharField(max_length=255, unique=False, blank=True,
                                 null=True)  # Need to change unique attr. to True
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    ref_url = models.TextField(null=True, blank=True)
    src_url = models.TextField(null=True, blank=True)
    utm_source = models.CharField(max_length=255, blank=True, null=True)
    # genre_id = models.ManyToManyField(Genre)
    # language_id = models.ManyToManyField(Language)
    ismail_verify = models.BooleanField(default=False)
    ismobile_verify = models.BooleanField(default=False)
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    is_blacklisted = models.BooleanField(default=False)  # if Songdew Admin have blacklisted the user
    is_staff = models.BooleanField(default=False)
    otp = models.IntegerField(blank=True, null=True)
    emailotp = models.IntegerField(blank=True, null=True)
    # artist_type = models.ManyToManyField(ArtistCat)
    # registered_from = models.IntegerField(choices=REGISTERED_FROM, null=True, blank=True)
    # register_step = models.PositiveIntegerField(choices=REGISTER_FOLLOWUP, default=1)
    facebook_access_token = models.CharField(max_length=255, null=True, blank=True)  # This saves fb user's `id` in it
    facebook_info = models.TextField(blank=True, null=True)  # Saving Json data about access token in it
    gmail_access_token = models.CharField(max_length=255, null=True, blank=True)  # This saves gmail user's `id` in it
    gmail_info = models.TextField(blank=True, null=True)  # Saving Json data about access token in it
    is_songdew_select = models.BooleanField(
        default=False)  # for marking artists which are needed to be listed in `coveted` songdew select
    newsletter_subscription = models.BooleanField(default=True)
    is_scr_guide_dashboard_read = models.BooleanField(default=False)
    is_scr_guide_schedule_read = models.BooleanField(default=False)
    is_scr_guide_claps_read = models.BooleanField(default=False)
    is_onboard = models.BooleanField(default=False)  # Is artist is listed on listener onboarding
    # artist_purpose = models.ManyToManyField(ArtistPurpose)
    verified_mail_date = models.DateField(blank=True, null=True)
    verified_mob_date = models.DateField(blank=True, null=True)
    whatsapp_number = models.CharField(max_length=255, null=True, blank=True)
    verified_whatsapp_date = models.DateField(blank=True, null=True)
    iswhatsapp_verify = models.BooleanField(default=False)
    whatsapp_otp = models.IntegerField(blank=True, null=True)
    is_test_account = models.SmallIntegerField(default=0)
    is_pro = models.SmallIntegerField(default=0)
    # status 			= models.BooleanField(default=True)

    is_partner = models.BooleanField(default=False)

    # Below field needs little background knowledge first
    # Right now social login(in case of 1st time user) from top right view with value `social_login_action` = 'register' or 'sign-in' requires to be shown
    # registration form(which actually works as updation form, we will get back to it later). We need to show this form only once in the user journey, so
    # adding this field.

    # registration_form_shown_once  = models.BooleanField(default=False)

    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = ['email']

    objects = SongdewUserManager()

    class Meta:

        db_table = '{0}_{1}'.format(settings.DB_TABLE_PREFIX, 'User')

        ordering = ['id']

        '''
        permissions = (
                ('view_user', "Can view Songdew Users"),
            )
        '''

    def save(self, *args, **kwargs):
        super(User, self).save(*args, **kwargs)
        if not self.slug_username:
            print("slug generation going on")
            username = self.username.replace(" ", "_")
            self.slug_username = slugify("{0}-{1}".format(username, self.id))
            self.username = username
            super(User, self).save(*args, **kwargs)

    def get_full_name(self):
        # The user is identified by their email address
        return self.email

    def get_short_name(self):
        # The user is identified by their email address
        return self.email

    # @property
    # def is_staff(self):
    # 	"Is the user a member of staff?"
    # 	# Simplest possible answer: All admins are staff
    # 	return self.is_admin

    def __str__(self):
        return self.username

    # return self.slug_username

    def check_jhoomla_password(self, password):
        from hashlib import md5

        if password is None:
            return False
        password = password.encode('utf-8')
        encoded = self.password.encode('utf-8')
        # check carefully this part:
        if b':' in encoded:
            hash, salt = encoded.split(':'.encode('utf-8'))
            return hash == md5(password + salt).hexdigest().encode('utf-8')
        else:
            return False

    def get_followers_list(self):
        pass

    def get_followers_count(self):
        return self.followings.count()

    def get_following_list(self):
        pass

    def get_following_count(self):
        return self.profile.all().first().following.count()

    def get_first_name(self):
        if self.profile.exists():
            return self.profile.all().first().first_name
        else:
            return None

    def get_last_name(self):
        if self.profile.exists():
            return self.profile.all().first().last_name
        else:
            return None

    def get_videos_count(self):
        return self.videos.filter(status=True, is_public=True).count()

    def get_playlist_count(self):
        return self.playlists.filter(is_deleted=False).count()



class UserProfile(models.Model):
    user = models.ForeignKey(
        User, related_name="profile", on_delete=models.SET_NULL, null=True
    )
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100, blank=True, null=True)
    _biography = models.TextField(blank=True, db_column="biography", default="")
    _cover_pic = models.ImageField(
        upload_to=user_cover_directory_path,
        blank=True,
        validators=[validate_image_file_extension],
        db_column="cover_pic",
    )
    _profile_pic = models.ImageField(
        upload_to=user_profile_directory_path,
        blank=True,
        validators=[validate_image_file_extension],
        db_column="profile_pic",
    )


    class Meta:

        db_table = "{0}_{1}".format(settings.DB_TABLE_PREFIX, "UserProfile")

        permissions = (("view_userprofile1", "Can view Songdew Users Profile"),)

    @property
    def profile_pic(self):
        if self._profile_pic is None or self._profile_pic == "":
            return None
        else:
            return self._profile_pic.url
