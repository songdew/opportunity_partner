import os

from datetime import datetime
from ckeditor.fields import RichTextField

from django.db import models
from django.db.models.signals import post_save
from django.core.exceptions import ValidationError
from django.conf import settings
from django.forms.fields import DateField
from django.dispatch import Signal
from django.dispatch import receiver
from django.shortcuts import get_list_or_404, get_object_or_404, reverse
from django.utils.text import slugify

from Users.models import User
from .utils import validate_image_file_extension, partner_logo_image_path, opp_tile_image_path, \
    opportunity_gallery_directory_path, opportunity_image_directory_path, opportunity_badge_directory_path, \
    user_original_song_directory_path, user_song_directory_path, validate_audio_file_extension, \
    user_song_album_art_directory_path, user_video_directory_path, validate_video_file_extension, \
    partner_opportunity_submission_directory_path

# from multiselectfield import MultiSelectField
# from artistCat.models import ArtistCards,ArtistCat
# from genre.models import Genre
# from songdew.config import opportunity_applied_content_path, partner_logo_image_path
# from songdewUser.models import User,UserSong,UserVideo
# from songdewUser.validators import validate_image_file_extension
# from songdew_email.template_mailer import template_mailer,generate_subject
# from mailer.views import save_email_logger,send_transactional_mail

from Users.models import User as PartnerUser

"""
Defining custom signal for handling Model.objects.update() operation 
"""
post_update = Signal(providing_args=["update_kwargs", ])


class Opportunity(models.Model):
    OPPORTUNITY_TYPES_CHOICE = (
        ('live_gig', 'Live Gig'),
        ('content_creation', 'Content Creation'),
        ('contests', 'Contests'),
        ('radio_play', 'Radio Play'),
        ('licensing', 'Licensing'),
        ('professional_service', 'Professional Service'),
        ('publication', 'Publication'),
        ('others', 'Others'),
        ('podcast', 'Podcast'),
        ('video_broadcast', 'Video Broadcast'),
        ('college_contest', 'College Contest'),
        ('production', 'Production')
    )

    OPPORTUNITY_CONTENT_TYPES_CHOICE = (
        ('new_content_only', 'New Content Only'),
        ('new_content_existing', 'New Content + From Existing'),
    )

    OPPORTUNITY_CATEGORY = (
        ('open', 'Open to all'),
        ('invite', 'Only by invite'),
    )

    REQUEST_INVITATION_CHOICE = (
        ('no', 'No'),
        ('yes', 'Yes')
    )

    UPCOMING_OPPORTUNITY = (
        ('no', 'No'),
        ('yes', 'Yes'),
    )

    OPPORTUNITY_LEVEL = (
        ('single_day', 'Single day'),
        ('multiple_day', 'Multiple day')
    )

    LEVEL_CHOICES = (
        ('college', 'College'),
        ('professional', 'Professional'),
        ('semi_professional', 'Semi_Professional'),
        ('anyone', 'Anyone')
    )

    TEAM_TYPES_CHOICE = (
        ('fix', 'Fix'),
        ('variable', 'Variable')
    )

    APPLICATION_FEE_TYPES_CHOICE = (
        ('no', 'No'),
        ('yes', 'Yes')
    )

    FOOD_CHOICE = (
        ('no', 'No'),
        ('yes', 'Yes')
    )

    BIO_COMPLETED_CHOICE = (
        ('no', 'No'),
        ('yes', 'Yes')
    )

    AUDIO_CHOICE = (
        ('no', 'No'),
        ('yes', 'Yes')
    )

    VIDEO_CHOICE = (
        ('no', 'No'),
        ('yes', 'Yes')
    )

    BADGE_ASSOCIATION = (
        ('yes', 'Yes'),
        ('no', 'No')
    )

    APPLYING_CHOICE = (
        ('only_confirmation', 'only confirmation'),
        ('upload_track', 'Upload Track(s)'),
        ('upload_video', 'Upload Video(s)'),
        ('google_form', 'google form')
    )

    OPPORTUNITY_MANAGED_TYPE = (
        ('artist_managed', 'Artist Managed'),
        ('songdew_managed', 'Songdew Managed')
    )

    ENTRY_CHOICE = (
        ('all_entries', 'All entries'),
        ('final_entries', 'Final entries'),
        ('shortlisted_entries', 'Shortlisted entries')
    )

    ARTIST_TYPE = (
        ('label', 'Label'),
        ('sound_engineer/studio', 'Sound Engineer/Studio'),
        ('video_editor/producer', 'Video Editor/Producer'),
        ('singer', 'Singer'),
    )

    LIST_OF_GENRE = (
        ('acoustic', 'Acoustic'),
        ('alternative', 'Alternative'),
        ('ambient', 'Ambient'),
        ('blues', 'Blues'),
        ('classical', 'Classical'),
        ('country', 'Country'),
        ('dance', 'Dance'),
        ('electronic', 'Electronic'),
        ('folk', 'Folk'),
        ('hip-hop', 'Hip-Hop'),
        ('indie', 'Indie'),
        ('jazz', 'Jazz'),
        ('latin', 'Latin'),
        ('metal', 'Metal'),
        ('pop', 'Pop'),
        ('punk', 'Punk'),
        ('r&b', 'R&B'),
        ('rap', 'Rap'),
        ('reggae', 'Reggae'),
        ('rock', 'Rock'),
        ('soul', 'Soul'),
        ('world', 'World'),
        ('other', 'Other'),
    )

    LIST_OF_LANGUAGE = (
        ('assamese', 'Assamese'),
        ('bengali', 'Bengali'),
        ('english', 'English'),
        ('gujarati', 'Gujarati'),
        ('hindi', 'Hindi'),
        ('kannada', 'Kannada'),
        ('malayalam', 'Malayalam'),
        ('marathi', 'Marathi'),
        ('odia', 'Odia'),
        ('punjabi', 'Punjabi'),
        ('tamil', 'Tamil'),
        ('telugu', 'Telugu'),
        ('urdu', 'Urdu'),
        ('other', 'Other'),
    )

    SUBMISSION = (
        ('songdew', 'Songdew'),
        ('google_form', 'Google Form'),
    )

    SUBMISSION_TYPE = (
        ('single_submission', 'Single Submission'),
        ('multiple_submission', 'Multiple Submission'),
    )

    PROFILE_COMPLETE = (
        ('no', 'No'),
        ('yes', 'Yes'),
    )

    RESPONSE_REQUIRED = (
        ('only_confirmation', 'Only Confirmation'),
        ('upload_tracks', 'Upload Tracks'),
        ('upload_videos', 'Upload Videos'),
    )
    user = models.ForeignKey(User, related_name='user_create_opportunities', on_delete=models.SET_NULL, null=True)
    title = models.CharField(max_length=255, default='', null=False, blank=False)
    is_prime = models.BooleanField(default=False)
    radio_agreement_required = models.BooleanField(default=False)
    opportunity_types_choice = models.CharField(choices=OPPORTUNITY_TYPES_CHOICE, max_length=255, default=False,
                                                null=False, blank=False)
    opportunity_category = models.CharField(choices=OPPORTUNITY_CATEGORY, max_length=255, default='', null=False,
                                            blank=False)
    opportunity_descrip = RichTextField(default='', null=False, blank=False)
    # opportunity_image = models.ImageField(upload_to='opportunity_applied_content_path/', blank=False, null=False, validators=[validate_image_file_extension])
    # opportunity_image_2 = models.ImageField(upload_to='opportunity_applied_content_path/', blank=True, null=True, validators=[validate_image_file_extension])
    # gallery_image_1 = models.ImageField(upload_to='gallary_image', blank=True, null=True, validators=[validate_image_file_extension])
    # gallery_image_2 = models.ImageField(upload_to='gallary_image', blank=True, null=True, validators=[validate_image_file_extension])
    # gallery_image_3 = models.ImageField(upload_to='gallary_image', blank=True, null=True, validators=[validate_image_file_extension])
    last_date_application = models.DateField('application date', help_text='last date of application')
    is_upcoming_opportunity = models.CharField(choices=UPCOMING_OPPORTUNITY, max_length=255, default=False)
    remove_from_listing = models.BooleanField(default=False)

    level = models.CharField(max_length=255, default=False)
    min_age = models.IntegerField(null=True)
    max_age = models.IntegerField(null=True)
    artist_type = models.CharField(choices=ARTIST_TYPE, max_length=255, default=False)
    genre_of_bands = models.CharField(choices=LIST_OF_GENRE, max_length=255, default=False)
    opportunity_language = models.CharField(choices=LIST_OF_LANGUAGE, max_length=255, default=False)

    about_partner = RichTextField()
    entry = models.CharField(choices=ENTRY_CHOICE, max_length=255, default=False, null=False, blank=False)

    rewards = RichTextField(default=False)
    reward_card_1 = RichTextField(default='', null=False, blank=False)
    term_and_cond = RichTextField(default='', null=False, blank=False)
    travel_acc = models.CharField(max_length=3, default="")
    food = models.CharField(choices=FOOD_CHOICE, max_length=255, default=False)
    badge_association = models.CharField(choices=BADGE_ASSOCIATION, max_length=255, default=False)

    # submission = models.CharField(choices=SUBMISSION,max_length=255,default=False, null=False, blank=False)
    submission_type = models.CharField(choices=SUBMISSION_TYPE, max_length=255, default=False, null=False, blank=False)
    opportunity_managed_type = models.CharField(choices=OPPORTUNITY_MANAGED_TYPE, max_length=255, default=False,
                                                null=False, blank=False)
    bio_to_complete = models.CharField(choices=PROFILE_COMPLETE, default=False, null=False, blank=False, max_length=255)
    opportunity_content_type = models.CharField(choices=OPPORTUNITY_CONTENT_TYPES_CHOICE, max_length=255, default=False,
                                                null=False, blank=False)
    audio_to_part_of_profile = models.CharField(choices=AUDIO_CHOICE, max_length=255, default=False, null=False,
                                                blank=False)
    video_to_part_of_profile = models.CharField(choices=VIDEO_CHOICE, max_length=255, default=False, null=False,
                                                blank=False)
    mode_of_applying = models.CharField(choices=RESPONSE_REQUIRED, max_length=255, default=False, null=False,
                                        blank=False)

    sms_text = models.CharField(max_length=100, default='')
    success_message = RichTextField(default="")

    partners_name = models.CharField(max_length=255, default='', null=False, blank=False)
    partners_email = models.CharField(max_length=255, null=False, blank=False)
    # creator = models.ForeignKey(PartnerUser, on_delete=models.SET_NULL, null=True)
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)

    status = models.BooleanField(default=True)  # for soft-delete
    is_published = models.BooleanField(default=False)  # Is opportunity live or not
    published_date = models.DateField('published date', null=True, blank=True)
    # winner = models.ForeignKey('OpportunityApplied', related_name='opportunity_winner', on_delete=models.SET_NULL,
    # null=True, blank=True)
    winner_declaration_date = models.DateTimeField(null=True, blank=True)

    ########################################################################################################################################

    # order   		   = models.IntegerField(null=True)
    # opportunity_slug   = models.SlugField(max_length=255,default=False)
    # GENRE_BANDS_CHOICE = ()

    # request_invitation   =  models.CharField(choices=REQUEST_INVITATION_CHOICE,max_length=255, default='')

    # # opportunity_managed_type 	= models.CharField(choices=OPPORTUNITY_MANAGED_TYPE,max_length=255)
    # opportunity_venue = models.CharField(max_length=255,null=True)
    # opportunity_city = models.CharField(max_length=255,null=True)
    # opportunity_level = models.CharField(choices=OPPORTUNITY_LEVEL,max_length=255,null=True)
    # opportunity_gig_starting_date = models.DateField(blank=True,null=True)
    # opportunity_gig_enter_time = models.TimeField(null=True)

    # genre_of_bands = models.CharField(max_length=255,default=False)
    # opportunity_language = models.CharField(max_length=255,default=False)
    # team = models.CharField(choices=TEAM_TYPES_CHOICE,max_length=255,null=True)
    # team_fix_size = models.IntegerField(default=0)
    # min_size = models.IntegerField(default=0)
    # max_size = models.IntegerField(default=0)

    # application_fee =models.CharField(choices=APPLICATION_FEE_TYPES_CHOICE,max_length=255,default=False, null=True, blank=True)
    # application_fee_amount = models.CharField(max_length=100,default=0, null=True, blank=True)
    # # term_and_cond = RichTextField(default=False, null=True, blank=True)
    # # travel_acc = models.CharField(max_length=255,default="yes")
    # # food = models.CharField(choices=FOOD_CHOICE,max_length=255,default=False)
    # number_of_bands_looking_for = models.IntegerField(default=25)
    # video_embed_code = models.CharField(max_length=255,default=False)
    # # badge_association = models.CharField(max_length=255,default=False)
    # submission_type = models.CharField(max_length=255,default=False)
    # link_url_box = models.CharField(max_length=255,default=False)
    # comment_box = models.CharField(max_length=255,default=False)
    # meta_descrip = models.CharField(max_length=255,default=False,  null=True, blank=True)
    # meta_title 		= models.CharField(max_length=255,default=False)
    # creative_brief = models.CharField(max_length=255,default=False, null=True, blank=True)
    # email_subject_line = models.CharField(max_length=255,default=False, null=True, blank=True)
    # email_sendy_mail_text = RichTextField(default=False,  null=True, blank=True)
    # # bio_to_complete = models.CharField(choices = BIO_COMPLETED_CHOICE,max_length=255,default=False,null=True)
    # bio_to_complete = models.BooleanField(default=True)
    # # the field audio_to_part_of_profile do not use AUDIO_CHOICE because we are not using django forms for that, make sure to NOT USE AUDIO_CHOICE

    # min_num_tracks_required = models.IntegerField()
    # # the field video_to_part_of_profile do not use VIDEO_CHOICE because we are not using django forms for that, make sure to NOT USE VIDEO_CHOICE
    # min_num_videos_required  = models.IntegerField()
    # # the field mode_of_applying do not use APPLYING_CHOICE because we are not using django forms for that, make sure to NOT USE APPLYING_CHOICE
    # mode_of_applying = models.CharField(choices=APPLYING_CHOICE,max_length=255,default=False)

    # """ Below two attributes are not in use. Delete only if you can manage migrations issue by yourself"""
    # mode_of_applying_upload_track = models.CharField(max_length=255,default=False)
    # mode_of_applying_upload_video = models.CharField(max_length=255,default=False)

    # mode_of_applying_google_form = models.CharField(max_length=255, default=False)
    # is_background_required = models.BooleanField(default=False) # If background color is required for the banner image
    # background_color = models.CharField(max_length=255,null=True) # self explanatory
    # is_banner_square = models.BooleanField(default=False) # is banner image square(True) or rectangle(False)

    # partners_name = models.CharField(max_length=255,null=True)'
    # partners_email = models.CharField(max_length=255,null=True)
    # is_partners_email_sent = models.BooleanField(default=False)
    # partner_validation_code = models.CharField(max_length=40,unique=True,null=True)
    # is_winner_not_required = models.BooleanField(default=False) #If songdew wants no winner to be declared , set this to True, this is non-reversible attribute'
    # shortlisted_date = models.DateTimeField(null=True)
    # winner_declaration_date = models.DateTimeField(null=True)
    # opportunity_shortlink = models.CharField(max_length = 255,null=True, blank=True)
    # sms_text	= models.CharField(max_length = 255,null=True, blank=True)
    # red_flag_email_subject = models.CharField(max_length = 255,null=True, blank=True )
    # is_college_contest = models.IntegerField(default=0)
    # upcoming_opportunity_message = RichTextField(default="")
    # is_flagship = models.BooleanField(default=False)

    # no_of_entry = models.IntegerField(default=0)

    # # partner_logo = models.ImageField(upload_to=partner_logo_image_path ,blank=True,null=True, validators=[validate_image_file_extension])
    # partner_logo = models.ImageField(upload_to='partner_logo_image_path' ,blank=True,null=True, validators=[validate_image_file_extension])
    # # reward_card_1 = RichTextField(default="")
    # # reward_card_2 = RichTextField(default="")
    # # reward_card_3 = RichTextField(default="")

    # key_message = RichTextField(default="")

    class Meta:
        db_table = '{0}_{1}'.format(settings.DB_TABLE_PREFIX, 'Opportunity')

        verbose_name = "opportunity"
        verbose_name_plural = "opportunities"

    def __str__(self):
        return "%s" % self.title

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('display_opportunity_detail', args=[str(self.opportunity_slug)])


class OpportunityGallery(models.Model):
    tile_image = models.ImageField(upload_to=opp_tile_image_path, blank=True, null=True,
                                   validators=[validate_image_file_extension])
    contest_image_path = models.ImageField(upload_to=opportunity_image_directory_path, max_length=255, blank=True,
                                           null=True, validators=[validate_image_file_extension])
    image_path_1 = models.ImageField(upload_to=opportunity_gallery_directory_path, max_length=255, blank=True,
                                     null=True, validators=[validate_image_file_extension])
    image_path_2 = models.ImageField(upload_to=opportunity_gallery_directory_path, max_length=255, blank=True,
                                     null=True, validators=[validate_image_file_extension])
    image_path_3 = models.ImageField(upload_to=opportunity_gallery_directory_path, max_length=255, blank=True,
                                     null=True, validators=[validate_image_file_extension])
    image_path_4 = models.ImageField(upload_to=opportunity_gallery_directory_path, max_length=255, blank=True,
                                     null=True, validators=[validate_image_file_extension])
    image_path_5 = models.ImageField(upload_to=opportunity_gallery_directory_path, max_length=255, blank=True,
                                     null=True, validators=[validate_image_file_extension])

    created_date = models.DateTimeField(default=datetime.now, blank=True)
    opportunity = models.OneToOneField(Opportunity, related_name='gallery', on_delete=models.CASCADE, null=True)

    class Meta:
        db_table = '{0}_{1}'.format(settings.DB_TABLE_PREFIX, 'OpportunityGallery')
        '''
        permissions = (
                ('view_opportunitygallery', 'Can view opportunity gallery'),
            )
        '''


class PartnerOpportunitySubmission(models.Model):
    DOMAIN_CHOICES = (
        ('artist_band', 'Artist/Band'),
        ('individual', 'Individual'),
        ('radio_channel', 'Radio Channel'),
        ('label', 'Label'),
        ('artist_manager', 'Artist Manager'),
        ('event_manager', 'Event Manager'),
        ('tv_channel', 'TV Channel'),
        ('college', 'College'),
        ('music_festival', 'Music Festival'),
        ('restaurant', 'Restaurant'),
        ('publication', 'Publication'),
        ('other', 'Others'),
    )

    STATUS = (
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
    )

    name = models.CharField(max_length=255, default='', null=False, blank=False)
    mobile = models.CharField(max_length=255, default='', null=False, blank=False)
    email = models.CharField(max_length=255, default='', null=False, blank=False)
    partner_domain = models.CharField(max_length=255, default='', null=False, blank=False, choices=DOMAIN_CHOICES)
    representee_name = models.CharField(max_length=255, default='', null=False, blank=False)
    opp_title = models.CharField(max_length=1000, default='', null=False, blank=False)
    opp_description = models.TextField(default='', null=False, blank=False)
    # opp_logo = models.ImageField(upload_to=partner_opportunity_submission_directory_path, blank=True, null=True, validators=[validate_image_file_extension])
    type_of_artist_or_content_required = models.CharField(max_length=255, default='', null=False, blank=False)
    rewards = models.CharField(max_length=255, default='', null=False, blank=False)
    num_of_artists_required = models.IntegerField(default=0, null=False, blank=False)
    created_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=255, default='pending', null=False, blank=False, choices=STATUS)
    partner_user = models.ForeignKey(User, related_name='user_give_partneropportunitysubmission', on_delete=models.SET_NULL, null=True)
    opportunity = models.ForeignKey(Opportunity, related_name='opportunity_partneropportunitysubmission', on_delete=models.SET_NULL, null=True)

    class Meta:
        db_table = '{0}_{1}'.format(settings.DB_TABLE_PREFIX, 'PartnerOpportunitySubmission')
        '''
        permissions = (
                ('view_partneropportunitysubmission', 'Can view partenropportunitysubmission'),
            )
        '''

        verbose_name = "partner_opportunity_submission"
        verbose_name_plural = "partner_opportunity_submissions"


class PartnerOpportunity(models.Model):
    OPPORTUNITY_TYPES_CHOICE = (
        ('live_gig', 'Live_gig'),
        ('content_creation', 'Content_creation'),
        ('contests', 'Contests'),
        ('radio_play', 'Radio_play'),
        ('licensing', 'Licensing'),
        ('professional_service', 'Professional_service'),
        ('publication', 'Publication'),
        ('others', 'Others'),
        ('podcast', 'Podcast'),
        ('video_broadcast', 'Video Broadcast'),
        ('college_contest', 'College Contest'),
        ('production', 'Production')

    )

    OPPORTUNITY_CONTENT_TYPES_CHOICE = (
        ('new_content', 'New Content Only'),
        ('from_existing', 'New Content + Existing'),

    )

    OPPORTUNITY_CATEGORY = (
        ('open', 'Open to all'),
        ('invite', 'Only by invite'),

    )

    REQUEST_INVITATION_CHOICE = (
        ('no', 'No'),
        ('yes', 'Yes')
    )

    OPPORTUNITY_LEVEL = (
        ('single_day', 'Single_day'),
        ('multiple_day', 'Multiple_day')
    )

    LEVEL_MULTI_CHOICE = (
        ('college', 'College'),
        ('professional', 'Professional'),
        ('semi_professional', 'Semi_Professional'),
        ('anyone', 'Anyone')
    )

    TEAM_TYPES_CHOICE = (
        ('fix', 'Fix'),
        ('variable', 'Variable')
    )

    APPLICATION_FEE_TYPES_CHOICE = (
        ('no', 'No'),
        ('yes', 'Yes')
    )

    FOOD_CHOICE = (
        ('no', 'No'),
        ('yes', 'Yes')
    )

    BIO_COMPLETED_CHOICE = (
        ('not_essential', 'Not Essential'),
        ('yes', 'Yes')
    )

    AUDIO_CHOICE = (
        ('no', 'No'),
        ('yes', 'Yes')
    )

    VIDEO_CHOICE = (
        ('no', 'No'),
        ('yes', 'Yes')
    )

    APPLYING_CHOICE = (
        ('only_confirmation', 'only confirmation'),
        ('upload_track', 'Upload Track(s)'),
        ('upload_video', 'Upload Video(s)'),
        ('google_form', 'google form')
    )

    OPPORTUNITY_MANAGED_TYPE = (
        ('artist_managed', 'artist managed'),
        ('songdew_managed', 'songdew managed')
    )

    ENTRY_CHOICE = (
        ('all_entries', 'All entries'),
        ('final_entries', 'Final entries'),
        ('shortlisted_entries', 'Shortlisted entries')
    )

    OPPORTUNITY_STATUS = (
        ('accept', 'Accept'),
        ('reject', 'Reject'),
        ('pending', 'Pending')
    )

    UPCOMING_OPPORTUNITY = (
        ('no', 'No'),
        ('yes', 'Yes'),
    )

    BADGE_ASSOCIATION = (
        ('no', 'No'),
        ('yes', 'Yes'),
    )

    SUBMISSION_TYPE = (
        ('single_submission', 'Single Submission'),
        ('multiple_submission', 'Multiple Submission'),
    )

    partner_user = models.ForeignKey(User, related_name='user_create_partneropportunities', on_delete=models.SET_NULL,
                                     null=True)
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)
    status = models.BooleanField(default=True)  # for soft-delete
    is_published = models.BooleanField(default=False)  # Is opportunity live or not
    published_date = models.DateField('published date', help_text='published date', null=True)
    order = models.IntegerField(null=True)
    opportunity_slug = models.SlugField(max_length=255, default=False)
    GENRE_BANDS_CHOICE = ()

    opportunity_category = models.CharField(choices=OPPORTUNITY_CATEGORY, max_length=255, default='')
    request_invitation = models.CharField(choices=REQUEST_INVITATION_CHOICE, max_length=255, default='')

    opportunity_managed_type = models.CharField(choices=OPPORTUNITY_MANAGED_TYPE, max_length=255, null=True, blank=True)
    title = models.CharField(max_length=255)
    opportunity_types_choice = models.CharField(choices=OPPORTUNITY_TYPES_CHOICE, max_length=255, default=False)
    opportunity_content_type = models.CharField(choices=OPPORTUNITY_CONTENT_TYPES_CHOICE, max_length=255, default=False)
    opportunity_venue = models.CharField(max_length=255, null=True)
    opportunity_city = models.CharField(max_length=255, null=True)
    opportunity_level = models.CharField(choices=OPPORTUNITY_LEVEL, max_length=255, null=True)
    opportunity_gig_starting_date = models.DateField(blank=True, null=True)
    opportunity_gig_enter_time = models.TimeField(blank=True, null=True)

    opportunity_descrip = RichTextField()
    partner = models.CharField(max_length=255,
                               null=True)  # Partner would refer to partner name i.e, Benadryl, Radio Mirchi etc
    about_partner = RichTextField()
    level = models.CharField(max_length=255, default=False)
    min_age = models.IntegerField(null=True)
    max_age = models.IntegerField(null=True)
    artist_type = models.CharField(max_length=255, default=False)
    genre_of_bands = models.CharField(max_length=255, default=False)
    opportunity_language = models.CharField(max_length=255, default=False)
    team = models.CharField(choices=TEAM_TYPES_CHOICE, max_length=255, null=True)
    team_fix_size = models.IntegerField(default=0)
    min_size = models.IntegerField(default=0)
    max_size = models.IntegerField(default=0)

    last_date_application = models.DateField('application date', help_text='last date of application')
    application_fee = models.CharField(choices=APPLICATION_FEE_TYPES_CHOICE, max_length=255, default=False, null=True,
                                       blank=True)
    application_fee_amount = models.CharField(max_length=100, default=0, null=True, blank=True)
    term_and_cond = RichTextField(default=False, null=True, blank=True)
    rewards = RichTextField(default=False)
    travel_acc = models.CharField(max_length=255, default="yes")
    food = models.CharField(choices=FOOD_CHOICE, max_length=255, default=False)
    number_of_bands_looking_for = models.IntegerField(default=25)
    video_embed_code = models.CharField(max_length=255, default=False)
    badge_association = models.CharField(choices=BADGE_ASSOCIATION, max_length=255, default=False)
    submission_type = models.CharField(max_length=255, choices=SUBMISSION_TYPE, default=False)
    link_url_box = models.CharField(max_length=255, null=True, blank=True)
    comment_box = models.CharField(max_length=255, default=False)
    meta_descrip = models.CharField(max_length=255, default=False, null=True, blank=True)
    meta_title = models.CharField(max_length=255, default=False)
    creative_brief = models.CharField(max_length=255, default=False, null=True, blank=True)
    email_subject_line = models.CharField(max_length=255, default=False, null=True, blank=True)
    email_sendy_mail_text = RichTextField(default=False, null=True, blank=True)
    # bio_to_complete = models.CharField(choices = BIO_COMPLETED_CHOICE,max_length=255,default=False,null=True)
    bio_to_complete = models.CharField(choices=BIO_COMPLETED_CHOICE, default=None, max_length=255, null=True,
                                       blank=True)
    # the field audio_to_part_of_profile do not use AUDIO_CHOICE because we are not using django forms for that, make sure to NOT USE AUDIO_CHOICE
    audio_to_part_of_profile = models.CharField(choices=AUDIO_CHOICE, max_length=255, default=False)
    min_num_tracks_required = models.IntegerField(null=True, blank=True)
    # the field video_to_part_of_profile do not use VIDEO_CHOICE because we are not using django forms for that, make sure to NOT USE VIDEO_CHOICE
    video_to_part_of_profile = models.CharField(choices=VIDEO_CHOICE, max_length=255, default=False)
    min_num_videos_required = models.IntegerField(null=True, blank=True)
    # the field mode_of_applying do not use APPLYING_CHOICE because we are not using django forms for that, make sure to NOT USE APPLYING_CHOICE
    mode_of_applying = models.CharField(choices=APPLYING_CHOICE, max_length=255, default=False)

    """ Below two attributes are not in use. Delete only if you can manage migrations issue by yourself"""
    mode_of_applying_upload_track = models.CharField(max_length=255, default=False)
    mode_of_applying_upload_video = models.CharField(max_length=255, default=False)

    mode_of_applying_google_form = models.CharField(max_length=255, default=False)
    is_background_required = models.BooleanField(default=False)  # If background color is required for the banner image
    background_color = models.CharField(max_length=255, null=True)  # self explanatory
    is_banner_square = models.BooleanField(default=False)  # is banner image square(True) or rectangle(False)

    partners_name = models.CharField(max_length=255, null=True)
    partners_email = models.CharField(max_length=255, null=True)
    is_partners_email_sent = models.BooleanField(default=False)
    partner_validation_code = models.CharField(max_length=40, unique=True, null=True)
    is_winner_not_required = models.BooleanField(
        default=False)  # If songdew wants no winner to be declared , set this to True, this is non-reversible attribute
    shortlisted_date = models.DateTimeField(null=True)
    winner_declaration_date = models.DateTimeField(null=True)
    opportunity_shortlink = models.CharField(max_length=255, null=True, blank=True)
    sms_text = models.CharField(max_length=255, null=True, blank=True)
    red_flag_email_subject = models.CharField(max_length=255, null=True, blank=True)
    is_college_contest = models.IntegerField(default=0)
    is_upcoming_opportunity = models.CharField(choices=UPCOMING_OPPORTUNITY, default=False, max_length=255)
    upcoming_opportunity_message = RichTextField(default="")
    remove_from_listing = models.BooleanField()  # 0: means it is not removed
    is_flagship = models.BooleanField(default=False)

    entry = models.CharField(choices=ENTRY_CHOICE, max_length=255, default=False)
    no_of_entry = models.IntegerField(default=0, null=True, blank=True)

    partner_logo = models.ImageField(upload_to=partner_logo_image_path, blank=True, null=True,
                                     validators=[validate_image_file_extension])
    reward_card_1 = RichTextField(default="")
    reward_card_2 = RichTextField(default="")
    reward_card_3 = RichTextField(default="")

    key_message = RichTextField(default="")
    success_message = RichTextField(default="")
    is_prime = models.BooleanField(default=False)
    radio_agreement_required = models.BooleanField(default=False)

    opportunity_status = models.CharField(choices=OPPORTUNITY_STATUS, max_length=255, default='pending')
    partner_opportunity_transfer_key = models.ForeignKey(Opportunity, related_name='partner_opportunity_transfer_key',
                                                         on_delete=models.CASCADE, null=True)

    class Meta:
        db_table = '{0}_{1}'.format(settings.DB_TABLE_PREFIX, 'PartnerOpportunity')
        '''
        permissions = (
                ('view_opportunity', 'Can view opportunity'),
            )
        '''

        verbose_name = "partner_opportunity"
        verbose_name_plural = "partner_opportunities"

    def save(self, *args, **kwargs):
        super(PartnerOpportunity, self).save(*args, **kwargs)
        if not self.opportunity_slug:
            print("slug generation going on")
            title = self.title.replace(" ", "_")
            self.opportunity_slug = slugify("{0}-{1}".format(title, self.id))
            super(PartnerOpportunity, self).save(*args, **kwargs)

    def __str__(self):
        return "%s" % self.id

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('display_opportunity_detail', args=[str(self.opportunity_slug)])


class PartnerOpportunityGallery(models.Model):
    tile_image = models.ImageField(upload_to=opp_tile_image_path, blank=True, null=True,
                                   validators=[validate_image_file_extension])
    contest_image_path = models.ImageField(upload_to=opportunity_image_directory_path, max_length=255, blank=True,
                                           null=True, validators=[validate_image_file_extension])
    image_path_1 = models.ImageField(upload_to=opportunity_gallery_directory_path, max_length=255, blank=True,
                                     null=True, validators=[validate_image_file_extension])
    image_path_2 = models.ImageField(upload_to=opportunity_gallery_directory_path, max_length=255, blank=True,
                                     null=True, validators=[validate_image_file_extension])
    image_path_3 = models.ImageField(upload_to=opportunity_gallery_directory_path, max_length=255, blank=True,
                                     null=True, validators=[validate_image_file_extension])
    image_path_4 = models.ImageField(upload_to=opportunity_gallery_directory_path, max_length=255, blank=True,
                                     null=True, validators=[validate_image_file_extension])
    image_path_5 = models.ImageField(upload_to=opportunity_gallery_directory_path, max_length=255, blank=True,
                                     null=True, validators=[validate_image_file_extension])

    created_date = models.DateTimeField(default=datetime.now, blank=True)
    opportunity = models.OneToOneField(PartnerOpportunity, related_name='gallery', on_delete=models.CASCADE, null=True)

    class Meta:
        db_table = '{0}_{1}'.format(settings.DB_TABLE_PREFIX, 'PartnerOpportunityGallery')
        '''
        permissions = (
                ('view_opportunitygallery', 'Can view opportunity gallery'),
            )
        '''


class PartnerOpportunityBadge(models.Model):
    badge_image = models.ImageField(upload_to=opportunity_badge_directory_path, max_length=255, blank=True, null=True,
                                    validators=[validate_image_file_extension])
    badge_name = models.CharField(max_length=255, default="default_badge_name")
    created_date = models.DateTimeField(default=datetime.now, blank=True)
    opportunity = models.OneToOneField(PartnerOpportunity, related_name='badge', on_delete=models.CASCADE, null=True)
    is_hidden = models.BooleanField(default=False)

    class Meta:
        db_table = '{0}_{1}'.format(settings.DB_TABLE_PREFIX, 'PartnerOpportunityBadge')
        '''
        permissions = (
                ('view_badge', 'Can view songdew badge'),
            )
        '''

    def __str__(self):
        return self.badge_name


class OpportunityAppliedQuerySet(models.QuerySet):
    __opportunity_id = 0

    def filter(self, *args, **kwargs):
        """
        Return a new QuerySet instance with the args ANDed to the existing
        set.
        """
        OpportunityAppliedQuerySet.__opportunity_id = kwargs.get('oppor', 0)
        return self._filter_or_exclude(False, *args, **kwargs)

    def update(self, **kwargs):
        res = super(OpportunityAppliedQuerySet, self).update(**kwargs)
        # The queryset will be altered after the update call
        # so no reason to send it.
        kwargs['opportunity_id'] = type(self).__opportunity_id
        post_update.send(sender=self.model, update_kwargs=kwargs)
        return res


# # class WhatsAppLogger(models.Model):
# # 	mobile = models.CharField(max_length=255,null=True)
# # 	user_id = models.IntegerField(default=0)
# # 	logger = RichTextField(default=False)
# # 	created_date 	= models.DateTimeField(auto_now_add=True)


# class User(models.Model):
#     name = models.CharField(max_length=255)
#     email = models.EmailField(unique=True, null=True)
#     mobile = models.CharField(max_length=14, null=True)
#
#     def __str__(self):
#         return self.name

#
# class UserSong(models.Model):
#     user = models.ForeignKey(User, related_name='songs', on_delete=models.SET_NULL, null=True)
#     title = models.CharField(max_length=255, null=True)
#     song_file = models.FileField(upload_to='user_song_directory_path')
#     cover_per_doc = models.FileField(upload_to='user_song_album_art_directory_path', blank=True, null=True)
#
#
# class UserVideo(models.Model):
#     user = models.ForeignKey(User, related_name='videos', on_delete=models.SET_NULL, null=True)
#     title = models.CharField(max_length=200)
#     song = models.ForeignKey(UserSong, related_name='videosongs', on_delete=models.SET_NULL, null=True, blank=True)
#     cover_pic = models.ImageField(upload_to='user_video_directory_path', blank=True, null=True,
#                                   validators=[validate_image_file_extension])
#     video_file = models.FileField(upload_to='user_video_directory_path', blank=True, null=True)

class UserSongManager(models.Manager):
    def get_queryset(self):
        return super(UserSongManager, self).get_queryset().filter(status=True)


class UserSong(models.Model):
    # class UserSong(SafeDeleteModel):
    user = models.ForeignKey(User, related_name='songs', on_delete=models.SET_NULL, null=True)
    slug_usersong = models.SlugField(max_length=255, null=True)
    song_file = models.FileField(upload_to=user_song_directory_path, validators=[validate_audio_file_extension])
    title = models.CharField(max_length=255, null=True)
    version = models.CharField(max_length=255, null=True)
    original_file = models.FileField(upload_to=user_original_song_directory_path,
                                     validators=[validate_audio_file_extension], null=True)
    # genre = models.ManyToManyField(Genre)
    subgenre = models.CharField(max_length=255, null=True)
    # language = models.ManyToManyField(Language)
    description = models.TextField(blank=True, null=True)
    tags = models.CharField(max_length=255, blank=True, null=True)
    # moods = models.ManyToManyField(Mood)
    composer = models.CharField(max_length=255, blank=True, null=True)
    is_public = models.BooleanField(default=False)
    is_downloadable = models.BooleanField(default=False)
    primary_artist = models.CharField(max_length=255, null=True, blank=True)
    # featured_artists = models.CharField(max_length=255,null=True,blank=True)
    # distribution_primary_artist = models.ForeignKey(SongDistributionArtistProfile, on_delete=models.SET_NULL,
    #                                                 related_name="songs_primary_artists", null=True)
    # distribution_featured_artists = models.ManyToManyField(SongDistributionArtistProfile,
    #                                                        related_name="songs_featured_artists")
    # distribution_secondary_artists = models.ManyToManyField(SongDistributionArtistProfile,
    #                                                         related_name="songs_distribution_artist")

    production_year = models.IntegerField(default=datetime.now().year)
    presave = models.BooleanField(default=False)
    remixer = models.CharField(max_length=255, null=True, blank=True)
    arranger = models.CharField(max_length=255, blank=True, null=True)
    author = models.CharField(max_length=255, blank=True, null=True)
    producer = models.CharField(max_length=255, null=True, blank=True)
    is_default = models.BooleanField(default=False)
    record_label = models.CharField(max_length=255, blank=True, null=True)
    buylink = models.CharField(max_length=255, blank=True, null=True)
    image = models.ImageField(upload_to=user_song_album_art_directory_path, null=True, blank=True,
                              validators=[validate_image_file_extension])
    status = models.BooleanField(default=True)
    inventory = models.IntegerField(default=100, null=True, blank=True)
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)
    is_paid = models.BooleanField(default=False)
    price = models.IntegerField(blank=True, null=True)
    is_album = models.BooleanField(default=False)  # Not in use right now
    artist_id = models.CharField(max_length=100, blank=True, default=0)  # deprecated column
    artists = models.ManyToManyField(User, related_name="song_artists")
    album_id = models.IntegerField(default=0)
    duration = models.CharField(max_length=100, blank=True)
    opportunity_id = models.IntegerField(default=0)  # Id of opportunity if this song is applied through it
    bitrate = models.PositiveIntegerField(default=0)
    remove_from_listing = models.IntegerField(default=0)
    ip = models.GenericIPAddressField(null=True)
    lyrics = models.TextField(blank=True, null=True)
    lyricist = models.CharField(max_length=255, blank=True, null=True)
    privacy = models.CharField(max_length=255, blank=True)
    is_published = models.BooleanField(default=False)  # Is digitally downloadable
    publish_date = models.DateTimeField(null=True)
    is_scheduled = models.BooleanField(default=False)  # Is album scheduled
    release_date = models.DateField(blank=True, null=True)
    other_release_date = models.DateField(blank=True, null=True)
    is_draft = models.BooleanField(default=False)
    is_songdew_select = models.BooleanField(default=False)
    featured_artists = models.TextField(blank=True, null=True)
    # production_year = models.CharField(max_length=255,blank=True)
    upc = models.CharField(max_length=255, blank=True, default="")
    isrc = models.CharField(max_length=255, blank=True, default="")
    isrc_sdnumber = models.IntegerField(default=0)
    rfca = models.IntegerField(default=0)
    # qr_code = models.ImageField(upload_to=usersong_qrcode_image_path, blank=True, null=True,
    #                             validators=[validate_image_file_extension], )
    qr_code_string = models.CharField(max_length=255, blank=True, null=True)
    # video_card_image = models.ImageField(upload_to=usersong_video_image_path, blank=True, null=True,
    #                                      validators=[validate_image_file_extension], )
    video_premiere_date = models.DateTimeField(null=True)
    air = models.IntegerField(default=0)
    companion = models.IntegerField(default=0)
    radio_gupshup = models.IntegerField(default=0)
    presave_link = models.CharField(max_length=255, blank=True)
    publish_on_other_platform = models.BooleanField(default=False)
    remove_from_fresh = models.BooleanField(default=False)
    is_code_requested = models.BooleanField(default=False)
    blog_url = models.CharField(max_length=255, null=True, blank=True)
    blog_flag = models.BooleanField(default=False)
    from_distribution = models.IntegerField(default=0)
    # from agreement.models import CreatedAgreement
    # agreement = models.ForeignKey(CreatedAgreement, related_name='song_agreement', on_delete=models.SET_NULL,
    #                               blank=True, null=True)
    ### more radio ##
    fever_fm = models.IntegerField(default=0)
    radio_city_freedom = models.IntegerField(default=0)
    radio_indigo = models.IntegerField(default=0)
    radio_one = models.IntegerField(default=0)
    is_PDL_submitted = models.IntegerField(default=0)
    is_explicit = models.BooleanField(default=False)
    top_fm = models.IntegerField(default=0)
    # spotify_album_uri = models.CharField(max_length=255, blank=True, null=True)

    # crbt_start = models.CharField(max_length=100, blank=True)
    # crbt_end = models.CharField(max_length=100, blank=True)
    # ytbe_content_id = models.IntegerField(default=0)
    # declaration = models.CharField(max_length=255, blank=True, null=True)
    # cover_permission = models.IntegerField(default=0)
    # cover_per_doc = models.FileField(upload_to=user_song_album_art_directory_path, blank=True, null=True)

    objects = models.Manager()  # the default manager

    active_objects = UserSongManager()

    # active_objects = SafeDeleteManager()

    class Meta:
        db_table = '{0}_{1}'.format(settings.DB_TABLE_PREFIX, 'UserSong')

        '''
        permissions = (
                ('view_usersong', 'Can view user songs'),
            )
        '''

    def save(self, *args, **kwargs):
        super(UserSong, self).save(*args, **kwargs)
        if not self.slug_usersong and self.title:  # title is saved in the db already
            print("slug_usersong generation going on")
            self.slug_usersong = slugify("{0}-{1}".format(self.title, self.id))  # slug generation
        if self.bitrate == '' and self.song_file.url is not None:
            self.bitrate = self._calculate_bitrate()
        if (self.isrc_sdnumber == 0 and self.isrc == '') and (self.id > 61758 and (
                self.from_distribution > 1 or self.user_id == settings.SONGDEW_USER_ID)) and self.user.is_test_account == 0 and self.status == True:
            lastIsrc = UserSong.objects.filter(isrc_sdnumber__gte=0).order_by('-isrc_sdnumber').values_list(
                'isrc_sdnumber')[0:1]
            self.isrc_sdnumber = lastIsrc[0][0] + 1
            self.isrc = "INSN" + str(self.isrc_sdnumber)

        if self.artist_id == '' or self.artist_id == 0 or self.artist_id is None:
            self.artist_id = self.user_id
        if int(self.album_id) > 0:
            self.is_album = True
            self.is_draft = False
        # if int(self.album_id) > 0:
        #     # from album.models import Album
        #     # album_songs = Album.objects.filter(id=self.album_id, music_tracks=self.id)
        #     # print(album_songs.exists())
        #     # print(album_songs.query)
        #     if album_songs.exists():
        #         pass
        #     else:
        #         userAlbum = Album.objects.get(id=self.album_id)
        #         userAlbum.music_tracks.add(UserSong.objects.get(id=self.id))
        #         userAlbum.save()

        super(UserSong, self).save(*args, **kwargs)

    def soft_delete(self):
        self.status = False
        self.save()

    def _calculate_bitrate(self):
        import mutagen

        if self.song_file:
            try:
                print("self.song_file", self.song_file)
                print("self.song_file.url", self.song_file.url)

                f = mutagen.File(settings.PROJECT_ROOT_MEDIA + '' + str(self.song_file))
                bitrate = f.info.bitrate / 1000
                return bitrate

            # with open(settings.PROJECT_ROOT_MEDIA + '' + str(self.song_file) ,"wb") as f:

            except Exception as e:
                print("Exception occured while calculating bitrate {}".format(e))
                return 0
        else:
            return 0

    def __str__(self):
        return self.title

    @property
    def song_likes(self):
        return 0
        try:
            return SongsActivity.objects.get(song_id=self.id).clap_count
        except SongsActivity.DoesNotExist:
            return 0

    def get_song_likes_by_user(self, user_id):
        return 0
        # from activity_logger.models import Songs
        # logger_record = Songs.objects.filter(song_id=self.id, action='like', user_id=user_id).order_by('id')
        if logger_record.exists():
            clap_count = 0
            # Iterating over every record in which user likes the song
            # counting its clap_value
            for record in logger_record:
                clap_count += record.clap_value

            return settings.MAX_CLAPS_PER_USER if clap_count > settings.MAX_CLAPS_PER_USER else clap_count

        else:

            return 0

    @property
    def song_comments_count(self):
        # Returns total count of comments (nested replies included) for song

        return self.song_comments.count()

    @property
    # def distribution_status(self):
    #     from PDL.models import PDLStatus
    #     try:
    #         if self.from_distribution > 1:
    #             pdl = PDLStatus.objects.filter(media_id=self.id, media_type='song').order_by('-id')[0:1]
    #             # print(pdl.query)
    #             if pdl.exists():
    #                 return pdl[0].status
    #             else:
    #                 return "Not Updated"
    #     except:
    #         return "Not Updated"

    @property
    def song_shares(self):
        return 0
        try:
            return SongsActivity.objects.get(song_id=self.id).share_count
        except SongsActivity.DoesNotExist:
            return 0

    @property
    # def radioTools(self):
    #     # if self.from_distribution > 1:
    #     from promo.models import ToolUnlocker
    #     radio_tool = ToolUnlocker.objects.filter(media_type='song', media_id=self.id, tool_detail__tool_type=1,
    #                                              tool_detail__status=True)
    #     if radio_tool.exists():
    #         return radio_tool
    #     return []

    @property
    def song_plays(self):
        return 0
        try:
            return SongsActivity.objects.get(song_id=self.id).play_count
        except SongsActivity.DoesNotExist:
            return 0

    @property
    def song_price(self):
        return self.price if self.is_paid else 0

    # @property
    # def pdl_upload(self):
    #     if self.isrc == '':
    #         return 0
    #     else:
    #         chk = PDLdataformat.objects.filter(media_id=self.id, media_type='song', data_status=1,
    #                                            pdl_data_token__isnull=False).count()
    #         return chk

    @property
    def song_image(self):
        if self.image is None or self.image == '':
            return None
        else:
            return self.image.url


class UserVideoManager(models.Manager):
    def get_queryset(self):
        return super(UserVideoManager, self).get_queryset().filter(status=True)


class UserVideo(models.Model):
    # class UserVideo(SafeDeleteModel):
    user = models.ForeignKey(User, related_name='videos', on_delete=models.SET_NULL, null=True)
    slug_uservideo = models.SlugField(max_length=255)
    song = models.ForeignKey(UserSong, related_name='videosongs', on_delete=models.SET_NULL, null=True, blank=True)
    cover_pic = models.ImageField(upload_to=user_video_directory_path, blank=True, null=True,
                                  validators=[validate_image_file_extension])
    title = models.CharField(max_length=200)
    description = models.TextField()
    # genre = models.ManyToManyField(Genre)
    # language = models.ManyToManyField(Language)
    composer = models.CharField(max_length=100)
    tags = models.CharField(max_length=100, blank=True, null=True)
    # moods = models.ManyToManyField(Mood)
    is_public = models.BooleanField(default=False)
    youtube_url = models.CharField(max_length=255, blank=True)
    youtube_video_id = models.CharField(max_length=255, null=True)
    video_file = models.FileField(upload_to=user_video_directory_path, validators=[validate_video_file_extension],
                                  blank=True, null=True)
    status = models.BooleanField(default=True)
    opportunity_id = models.IntegerField(null=True)  # Id of opportunity if this video is applied through it
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)
    is_submit_tv = models.BooleanField(default=False)
    is_submit_website = models.BooleanField(default=False)
    is_songdew_select = models.BooleanField(default=False)
    remove_from_listing = models.IntegerField(default=0)
    video_released = models.CharField(max_length=255, null=True, blank=True)
    track_embedded = models.CharField(max_length=255, null=True, blank=True)
    track_released = models.CharField(max_length=255, null=True, blank=True)
    cbfc_certificate = models.CharField(max_length=255, null=True, blank=True)
    usermessage = models.TextField(null=True, blank=True)
    objects = models.Manager()  # the default manager, would work same as all_objects manager of SoftDeletionModel
    active_objects = UserVideoManager()

    # active_objects = SafeDeleteManager()

    class Meta:
        db_table = '{0}_{1}'.format(settings.DB_TABLE_PREFIX, 'UserVideo')

        '''
        permissions = (
                ('view_uservideo', 'Can view user videos'),
            )
        '''

    # def save(self, *args, **kwargs):
    #     super(UserVideo, self).save(*args, **kwargs)
    #     if not self.slug_uservideo and self.title:  # title is saved in the db already
    #         print("slug_uservideo generation is going on")
    #         self.slug_uservideo = slugify("{0}-{1}".format(self.title, self.id))
    #
    #     from SongdewAPI.trending.utils import get_youtube_video_id
    #     print("youube is ", self.youtube_url)
    #     youtube_video_id = get_youtube_video_id(self.youtube_url)
    #     self.youtube_video_id = youtube_video_id
    #     oppID = self.opportunity_id if self.opportunity_id is not None else 0
    #     if self.is_submit_tv == 1 or (oppID > 1000):
    #         from songdew_tv.models import Ticket
    #         existTicket = Ticket.objects.filter(ticket_id=self.id)
    #         if existTicket.exists():
    #             print("no need to save")
    #         else:
    #             tic = Ticket()
    #             tic.title = self.title
    #             tic.assignee_id = 62
    #             tic.ticket_id = self.id
    #             tic.videoid_id = self.id
    #             tic.created_at = self.created_date
    #             tic.youtube_url = self.youtube_url
    #             if self.is_submit_tv == 1:
    #                 tic.source = '2'
    #             else:
    #                 tic.source = '1'
    #             tic.status = 'TO_DO'
    #             tic.save()
    #
    #     super(UserVideo, self).save(*args, **kwargs)

    def soft_delete(self):
        self.status = False
        self.save()

    # @property
    # def video_likes(self):
    #     try:
    #         return VideosActivity.objects.get(video_id=self.id).clap_count
    #     except VideosActivity.DoesNotExist:
    #         return 0
    #
    # def get_video_likes_by_user(self, user_id):
    #     from activity_logger.models import Videos
    #     logger_record = Videos.objects.filter(video_id=self.id, action='like', user_id=user_id)
    #
    #     if logger_record.exists():
    #
    #         clap_count = 0
    #         # Iterating over every record in which user likes the song
    #         # counting its clap_value
    #         for record in logger_record:
    #             clap_count += record.clap_value
    #
    #         return settings.MAX_CLAPS_PER_USER if clap_count > settings.MAX_CLAPS_PER_USER else clap_count
    #
    #
    #     else:
    #         return 0

    @property
    def video_comments(self):
        return 0

    # @property
    # def video_shares(self):
    #     try:
    #         return VideosActivity.objects.get(video_id=self.id).share_count
    #     except VideosActivity.DoesNotExist:
    #         return 0

    # @property
    # def video_plays(self):
    #     try:
    #         return VideosActivity.objects.get(video_id=self.id).play_count
    #     except VideosActivity.DoesNotExist:
    #         return 0

    def __str__(self):
        return self.title


class OpportunityApplied(models.Model):
    user = models.ForeignKey(User, related_name='user_applied_opportunities', on_delete=models.SET_NULL, null=True)
    oppor = models.ForeignKey(Opportunity, related_name='applieds', on_delete=models.SET_NULL, null=True)
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)
    is_completed = models.BooleanField(default=False)
    is_shortlisted = models.NullBooleanField()
    # is_rejected = models.BooleanField(default=False)
    # rejected_date = models.DateTimeField(null=True)
    badge_hidden_on_profile = models.IntegerField(default=0)
    is_winner = models.NullBooleanField()
    is_shortlist_mail_sent = models.NullBooleanField()
    shortlisted_date = models.DateTimeField(null=True)
    is_winner_mail_sent = models.NullBooleanField()
    winner_announced_date = models.DateTimeField(null=True)
    user_manually_added = models.BooleanField(default=False)
    apply_mode = models.CharField(max_length=10, null=True, blank=True)
    objects = OpportunityAppliedQuerySet.as_manager()

    def save(self, *args, **kwargs):
        super(OpportunityApplied, self).save(*args, **kwargs)
        if self.is_completed:  # agreement_content is saved in the db already
            # print("is_completed is ",str(self.is_completed))
            try:
                print("is_completed is try", str(self.is_completed))
                saved_oppor = OpportunitySaved.objects.get(oppor=self.oppor, user=self.user)
                saved_oppor.is_saved = False
                saved_oppor.upcoming = False
                saved_oppor.save()
            except OpportunitySaved.DoesNotExist:
                print("is_completed is e", str(self.is_completed))

    # super(OpportunityApplied,self).save(*args,**kwargs)

    class Meta:
        db_table = '{0}_{1}'.format(settings.DB_TABLE_PREFIX, 'OpportunityApplied')
        '''
        permissions = (
                ('view_opportunityapplied', 'Can view applied opportunities'),
            )
        '''

    def __str__(self):
        return "%s" % self.id

    def last_applied_on(self):
        return self.updated_date if self.is_completed else None


class OpportunityAppliedTracks(models.Model):
    opportunity = models.ForeignKey(Opportunity, related_name='applied_tracks', on_delete=models.SET_NULL, null=True)
    user = models.ForeignKey(User, related_name='user_applied_tracks', on_delete=models.SET_NULL, null=True)
    song_id = models.ForeignKey(UserSong, related_name='opportunity_applied_tracks', on_delete=models.SET_NULL,
                                null=True)
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)
    is_shortlisted = models.NullBooleanField()
    is_winning_entry = models.NullBooleanField()
    is_mobile_verified = models.BooleanField(default=False)
    # radio_agreement = models.BooleanField(default=False)

    class Meta:
        db_table = '{0}_{1}'.format(settings.DB_TABLE_PREFIX, 'OpportunityAppliedTracks')
        '''
        permissions = (
                ('view_opportunityappliedtracks', 'Can view applied opportunties tracks'),
            )
        '''

    def __str__(self):
        return "%s" % self.id


class OpportunityAppliedVideos(models.Model):
    opportunity = models.ForeignKey(Opportunity, related_name='applied_videos', on_delete=models.SET_NULL, null=True)
    user = models.ForeignKey(User, related_name='user_applied_videos', on_delete=models.SET_NULL, null=True)
    video_id = models.ForeignKey(UserVideo, related_name='opportunity_applied_videos', on_delete=models.SET_NULL,
                                 null=True)
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)
    is_shortlisted = models.NullBooleanField()
    is_winning_entry = models.NullBooleanField()

    is_mobile_verified = models.BooleanField(default=False)

    class Meta:
        db_table = '{0}_{1}'.format(settings.DB_TABLE_PREFIX, 'OpportunityAppliedVideos')
        '''
        permissions = (
                ('view_opportunityappliedvideos', 'Can view applied opportunities videos'),
            )
        '''

    def __str__(self):
        return "%s" % self.id


# class OpportunityAppliedTracks(models.Model):
#     opportunity = models.ForeignKey(Opportunity, related_name='applied_tracks', on_delete=models.SET_NULL, null=True)
#     user = models.ForeignKey(User, related_name='user_applied_tracks', on_delete=models.SET_NULL, null=True)
#     song_id = models.ForeignKey(UserSong, related_name='opportunity_applied_tracks', on_delete=models.SET_NULL,
#                                 null=True)
#     created_date = models.DateTimeField(auto_now_add=True)
#     updated_date = models.DateTimeField(auto_now=True)
#     is_shortlisted = models.NullBooleanField()
#     is_winning_entry = models.NullBooleanField()
#     is_mobile_verified = models.BooleanField(default=False)
#     radio_agreement = models.BooleanField(default=False)
#
#     class Meta:
#         db_table = '{0}_{1}'.format(settings.DB_TABLE_PREFIX, 'OpportunityAppliedTracks')
#         '''
#         permissions = (
#                 ('view_opportunityappliedtracks', 'Can view applied opportunties tracks'),
#             )
#         '''
#
#     def __str__(self):
#         return "%s" % self.id
#
#
# class OpportunityAppliedVideos(models.Model):
#     opportunity = models.ForeignKey(Opportunity, related_name='applied_videos', on_delete=models.SET_NULL, null=True)
#     user = models.ForeignKey(User, related_name='user_applied_videos', on_delete=models.SET_NULL, null=True)
#     video_id = models.ForeignKey(UserVideo, related_name='opportunity_applied_videos', on_delete=models.SET_NULL,
#                                  null=True)
#     created_date = models.DateTimeField(auto_now_add=True)
#     updated_date = models.DateTimeField(auto_now=True)
#     is_shortlisted = models.NullBooleanField()
#     is_winning_entry = models.NullBooleanField()
#
#     is_mobile_verified = models.BooleanField(default=False)
#
#     class Meta:
#         db_table = '{0}_{1}'.format(settings.DB_TABLE_PREFIX, 'OpportunityAppliedVideos')
#         '''
#         permissions = (
#                 ('view_opportunityappliedvideos', 'Can view applied opportunities videos'),
#             )
#         '''
#
#     def __str__(self):
#         return "%s" % self.id


# class OpportunityApplied(models.Model):
#     user = models.ForeignKey(User, related_name='user_applied_opportunities', on_delete=models.SET_NULL, null=True)
#     oppor = models.ForeignKey(Opportunity, related_name='applieds', on_delete=models.SET_NULL, null=True)
#     created_date = models.DateTimeField(auto_now_add=True)
#     updated_date = models.DateTimeField(auto_now=True)
#     is_shortlisted = models.BooleanField(default=False)
#     is_rejected = models.BooleanField(default=False)
#     is_winner = models.BooleanField(default=False)
#     shortlisted_date = models.DateTimeField(null=True, blank=True)
#     rejected_date = models.DateTimeField(null=True, blank=True)
#     winner_announced_date = models.DateTimeField(null=True, blank=True)
#     badge_hidden_on_profile = models.IntegerField(default=0)
#     is_shortlist_mail_sent = models.BooleanField()
#     is_winner_mail_sent = models.BooleanField()
#     user_manually_added = models.BooleanField(default=False)
#     apply_mode = models.CharField(max_length=10, null=True, blank=True)
#     is_completed = models.BooleanField(default=False)
#     objects = OpportunityAppliedQuerySet.as_manager()
#     track = models.ForeignKey(OpportunityAppliedTracks, related_name='applied', on_delete=models.SET_NULL, null=True)
#     video = models.ForeignKey(OpportunityAppliedVideos, related_name='applied', on_delete=models.SET_NULL, null=True,
#                               blank=True)
#
#     def save(self, *args, **kwargs):
#         super(OpportunityApplied, self).save(*args, **kwargs)
#         if self.is_shortlisted and self.is_rejected:
#             raise ValidationError("Can't be shortlisted and rejected at the same time")
#         if self.is_shortlisted and self.shortlisted_date is None:
#             self.shortlisted_date = datetime.now()
#             self.save()
#         if self.is_winner and self.winner_announced_date is None:
#             self.winner_announced_date = datetime.now()
#             self.save()
#         if self.is_rejected and self.rejected_date is None:
#             self.rejected_date = datetime.now()
#             self.save()
#         if not self.is_rejected and self.rejected_date is not None:
#             self.rejected_date = None
#             self.save()
#         if not self.is_winner and self.winner_announced_date is not None:
#             self.winner_announced_date = None
#             self.save()
#         if not self.is_shortlisted and self.shortlisted_date is not None:
#             self.shortlisted_date = None
#             self.save()
#         if self.is_completed:  # agreement_content is saved in the db already
#             # print("is_completed is ",str(self.is_completed))
#             try:
#                 print("is_completed is try", str(self.is_completed))
#                 saved_oppor = OpportunitySaved.objects.get(oppor=self.oppor, user=self.user)
#                 saved_oppor.is_saved = False
#                 saved_oppor.upcoming = False
#                 saved_oppor.save()
#             except OpportunitySaved.DoesNotExist:
#                 print("is_completed is e", str(self.is_completed))
#
#     class Meta:
#         verbose_name = "Opportunity Participant"
#         verbose_name_plural = "Opportunity Participants"
#         db_table = '{0}_{1}'.format(settings.DB_TABLE_PREFIX, 'OpportunityApplied')
#         '''
#         permissions = (
#                 ('view_opportunityapplied', 'Can view applied opportunities'),
#             )
#         '''
#
#     def __str__(self):
#         return "%s" % self.id
#
#     def last_applied_on(self):
#         return self.updated_date if self.is_completed else None


# class OpportunityMeta(models.Model):
# 	order_on_rhs_widget = models.BooleanField(default=False) # Showing prioritized opportunities on RHS widget

# 	class Meta:
# 		db_table = '{0}_{1}'.format(settings.DB_TABLE_PREFIX,'OpportunityMeta')
# 		'''
# 		permissions = (
# 				('view_opportunitymeta', 'Can view meta opportunity '),
# 			)
# 		'''


class OpportunitySaved(models.Model):
    user = models.ForeignKey(User, related_name='user_saved_opportunities', on_delete=models.SET_NULL, null=True)
    oppor = models.ForeignKey(Opportunity, related_name='saved', on_delete=models.SET_NULL, null=True)
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)
    is_saved = models.BooleanField(default=False)
    upcoming = models.BooleanField(default=False)
    objects = OpportunityAppliedQuerySet.as_manager()

    class Meta:
        db_table = '{0}_{1}'.format(settings.DB_TABLE_PREFIX, 'OpportunitySaved')
        '''
        permissions = (
                ('view_opportunitysaved', 'Can view saved opportunities'),
            )
        '''

    def __str__(self):
        return "%s" % self.id


class Genre(models.Model):
    name = models.CharField(max_length=255)
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)
    status = models.BooleanField(default=False)
    # image = models.ImageField(upload_to=genre_image_directory_path, null=True, blank=True,
    #                           validators=[validate_image_file_extension])
    is_onboard = models.BooleanField(default=False)

    # _var = models.BooleanField(default=False)

    class Meta:
        db_table = '{0}_{1}'.format(settings.DB_TABLE_PREFIX, 'Genre')
        '''
        permissions = (
                ('view_genre', 'Can view  Genre'),
            )
        '''

    def __str__(self):
        return self.name


class Language(models.Model):
    name = models.CharField(max_length=255)
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)
    status = models.BooleanField(default=False)
    # image 			= models.ImageField(upload_to=language_image_directory_path,null=True,blank=True,validators=[validate_image_file_extension])
    is_onboard = models.BooleanField(default=False)

    class Meta:
        db_table = '{0}_{1}'.format(settings.DB_TABLE_PREFIX, 'Language')
        '''
		permissions = (
				('view_language', 'Can view Language'),
			)
	    '''

        def __str__(self):
            return self.name


class ArtistCat(models.Model):
    name = models.CharField(max_length=255)
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)
    status = models.BooleanField(default=False)

    class Meta:
        db_table = '{0}_{1}'.format(settings.DB_TABLE_PREFIX, 'ArtistCat')
        '''
        permissions = (
            ('view_artistcat', 'Can view Songdew Artist Catagory'),
        )
        '''

    def __str__(self):
        return self.name

# class OpportunityMultiLanguage(models.Model):
# 	oppor 	= models.ForeignKey(Opportunity,related_name='multilang',on_delete=models.SET_NULL,null=True)
# 	lang 	= models.CharField(max_length=20)
# 	description = RichTextField(default="")
# 	about_partner = RichTextField(default="")
# 	term_and_cond = RichTextField(default="")

# 	key_message =  RichTextField(default="")
# 	rewards =  RichTextField(default="")
# 	is_published    = models.BooleanField(default=False)
# 	status 			= models.BooleanField(default=True)
# 	created_date 	= models.DateTimeField(auto_now_add=True)
# 	updated_date 	= models.DateTimeField(auto_now=True)

# 	class Meta:
# 		db_table = '{0}_{1}'.format(settings.DB_TABLE_PREFIX,'OpportunityMultiLanguage')
# 		'''
# 		permissions = (
# 				('view_opportunitymultilanguage', 'Can view Opportunity MultiLanguage'),
# 			)
# 		'''


# class OpportunityInvitation(models.Model):
# 	user 			= models.ForeignKey(User,related_name='artist_invitation',on_delete=models.SET_NULL,null=True)
# 	oppor 			= models.ForeignKey(Opportunity,related_name='opportunity_invitation',on_delete=models.SET_NULL,null=True)
# 	created_date 	= models.DateTimeField(auto_now_add=True)
# 	sent_date 		= models.DateTimeField(null=True)
# 	mail_sent		= models.IntegerField(default=0)
# 	frontend_request = models.IntegerField(default=0) #1 will incase of requested invite

# 	class Meta:
# 		db_table = '{0}_{1}'.format(settings.DB_TABLE_PREFIX,'OpportunityInvitation')
# 		'''
# 		permissions = (
# 				('view_opportunityinvitation', 'Can view Opportunity Invitation'),
# 		)
# 		'''


# class OpportunityInvitationMessage(models.Model):
# 	oppor 			= models.ForeignKey(Opportunity,related_name='opportunity_invitation_message',on_delete=models.SET_NULL,null=True)
# 	subject         = models.CharField(max_length=255)
# 	message			= RichTextField()
# 	created_date 	= models.DateTimeField(auto_now_add=True)
# 	updated_date 	= models.DateTimeField(auto_now=True)
# 	status			= models.BooleanField(default=True)

# 	class Meta:
# 		db_table = '{0}_{1}'.format(settings.DB_TABLE_PREFIX,'OpportunityInvitationMessage')
# 		'''
# 		permissions = (
# 				('view_opportunityinvitationmessage', 'Can view Opportunity Invitation Message'),
# 		)
# 		'''


# @receiver(post_save, sender = OpportunityApplied)
# def winner_card_email(sender, instance, created, **kwargs):

# 	try:
# 		print(instance.is_winner)
# 		if instance.is_winner and hasattr(instance, 'signal_check_param'):

# 			opportunity =  instance.oppor
# 			user = instance.user

# 			sender_mail = settings.FROM_EMAIL
# 			receiver_mail = user.email
# 			'''
# 			nq = ManageArtistCards()
# 			crd = nq.genrateOppWinner(opportunity.id, opportunity.title, opportunity.gallery.contest_image_path)
# 			'''
# 			cardpath = ''
# 			if not instance.is_winner_mail_sent:
# 				print("yes i m here not sent")
# 				print(instance.oppor)
# 				try:

# 					artistcard=ArtistCards.objects.filter(media_id = opportunity.id,user_id = user.id,card_type="opportunity",media_type="opportunity_winner")
# 					#print(artistcard.query)
# 					if artistcard.exists():
# 						cardpath = artistcard[0].card_path.url
# 					'''
# 					opportunity_badge = OpportunityBadge.objects.filter(opportunity=opportunity.id)
# 					if opportunity_badge.exists():
# 						badge = opportunity_badge[0].badge_image.url
# 					else:
# 						badge=""
# 					'''
# 					badge=""


# 					context = { 'winning_artist_name': user.profile.first().first_name,
# 								'domain_url':settings.DOMAIN_URL,
# 								'artist_profile_link': settings.DOMAIN_URL +'/'+ user.slug_username,
# 								'opportunity_name':opportunity.title,
# 								'opportunity_url':settings.DOMAIN_URL + '/opportunity/' + opportunity.opportunity_slug,
# 								'opportunity_card':cardpath,
# 								'opportunity_badge':badge,
# 								'is_banner_square':opportunity.is_banner_square,
# 								'is_background_required':opportunity.is_background_required,
# 								'background_color':opportunity.background_color

# 								}
# 					print(context)
# 					if opportunity.id==759:
# 						subject = generate_subject(context,"opportunity_MG_winner_mailer")
# 						plain_message = 'opportunity_MG_winner_mailer'

# 						html_message = template_mailer("opportunity_MG_winner_mailer",context)
# 					elif opportunity.id == 900:
# 						subject = generate_subject(context, "opportunity_winner_mailer_900")
# 						plain_message = 'opportunity_winner_mailer_900'

# 						html_message = template_mailer("opportunity_winner_mailer_900", context)
# 					elif opportunity.id == 909:
# 						subject = generate_subject(context, "opportunity_winner_mailer_909")
# 						plain_message = 'opportunity_winner_mailer_909'

# 						html_message = template_mailer("opportunity_winner_mailer_909", context)
# 					else:
# 						subject = generate_subject(context,"opportunity_winner_mailer")
# 						plain_message = 'opportunity_winner_mailer'

# 						html_message = template_mailer("opportunity_winner_mailer",context)

# 					content_type = "opportunity_winner_{0}_artist_{1}".format(opportunity.id,user.id)

# 					print("generateeeee", subject)
# 					# instance.is_winner_mail_sent = True
# 					# instance.save
# 					OpportunityApplied.objects.filter(oppor=opportunity,user=user).update(is_winner_mail_sent=True)
# 					is_new_entry, _id = save_email_logger(sender_mail,receiver_mail,subject,plain_message,html_message,status=0,content_type=content_type)
# 					if is_new_entry:
# 						mail_sent = send_transactional_mail(subject, plain_message, sender_mail, [receiver_mail],
#                                             html_message, _id)

# 				except Exception as e:
# 					print("send_mail() method throws an error :-> {}".format(e))

# 	except Exception as e:
# 		print(e)


# from dashboard.models import UserTask, DashboardTask


# @receiver(post_save, sender=OpportunityApplied)
# def opportunity_task_for_new_user(sender, instance, created, **kwargs):
#     print("ye i am in oppapp")
#     if created:
#         tasks = UserTask.objects.filter(
#             user_id=instance.user_id,
#             task_id=DashboardTask.objects.get(slug_task="opportunity-participation").id,
#         )
#         if tasks.exists():
#            task= tasks[0]
#            if task.completed == False:
#               task.complete = instance.is_completed
#               task.save()
#               print("Opportunity applied")
