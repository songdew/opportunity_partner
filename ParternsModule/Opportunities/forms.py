from ckeditor.widgets import CKEditorWidget
from django import forms
from django.contrib.admin.widgets import AdminDateWidget, AdminTimeWidget

from .models import PartnerOpportunity, ArtistCat, Genre, Language, PartnerOpportunitySubmission


queryset = Genre.objects.all()
GENRE_OPTIONS = ((i.name, i.name) for i in queryset)

queryset = Language.objects.all()
LANGUAGE_OPTIONS = [(i.name, i.name) for i in queryset]

queryset = ArtistCat.objects.all()
ARTIST_TYPE_OPTIONS = ((i.name, i.name) for i in queryset)


class PartnerOpportunityAdminForm(forms.ModelForm):
    required_css_class = 'required'

    title = forms.CharField(required=True, label='Title')
    is_prime = forms.BooleanField(label='Is Prime', required=False)
    radio_agreement_required = forms.BooleanField(label='Radio Agreement Required', required=False)
    opportunity_types_choice = forms.ChoiceField(label='Opportunity Type', choices=PartnerOpportunity.OPPORTUNITY_TYPES_CHOICE, required=True, widget=forms.RadioSelect)
    opportunity_venue = forms.CharField(label='Opportunity Venue', required=False)
    opportunity_city = forms.CharField(label='Opportunity City', required=False)
    opportunity_gig_starting_date = forms.DateField(label='Opportunity Gig Starting Date', required=False, widget=AdminDateWidget())
    opportunity_gig_enter_time = forms.TimeField(label='Opportunity Gig Enter Time', required=False, widget=AdminTimeWidget())
    opportunity_category = forms.ChoiceField(label='Opportunity Category', choices=PartnerOpportunity.OPPORTUNITY_CATEGORY, required=True, widget=forms.RadioSelect)
    request_invitation = forms.ChoiceField(label='Request Invitation', choices=PartnerOpportunity.REQUEST_INVITATION_CHOICE, required=False, widget=forms.RadioSelect)
    opportunity_descrip = forms.CharField(label='Opportunity Description', required=True, widget=CKEditorWidget( attrs={'class': 'form-control'}))
    tile_image = forms.ImageField(label='Opportunity Image (listing/detail)', required=True)
    contest_image_path = forms.ImageField(label='Opportunity Image (Emailer/Old Images)', required=False)
    image_path_1 = forms.ImageField(label='Gallery Image 1', required=False)
    image_path_2 = forms.ImageField(label='Gallery Image 2', required=False)
    image_path_3 = forms.ImageField(label='Gallery Image 3', required=False)
    last_date_application = forms.DateField(label='Last Date of Application', required=True, widget=AdminDateWidget())
    is_upcoming_opportunity = forms.ChoiceField(label='Is Upcoming Opportunity', required=False, choices=PartnerOpportunity.UPCOMING_OPPORTUNITY, widget=forms.RadioSelect)
    remove_from_listing = forms.BooleanField(label='Remove From Listing', required=False)

    level = forms.MultipleChoiceField(label='Level', choices=PartnerOpportunity.LEVEL_MULTI_CHOICE, required=True, widget=forms.CheckboxSelectMultiple)
    min_age = forms.IntegerField(label='Min Age', required=False)
    max_age = forms.IntegerField(label='Max Age', required=False)
    artist_type = forms.MultipleChoiceField(label='Artist Type', required=False, choices=ARTIST_TYPE_OPTIONS)
    genre_of_bands = forms.MultipleChoiceField(label='Genre of Bands', required=False, choices=GENRE_OPTIONS)
    opportunity_language = forms.MultipleChoiceField(label='Opportunity Language', required=False, choices=LANGUAGE_OPTIONS)

    partners_name = forms.CharField(label='Partners Name', required=True)
    partners_email = forms.EmailField(label='Partners Email', required=True)
    about_partner = forms.CharField(label='About Partner', required=False, widget=CKEditorWidget(attrs={'class': 'form-control'}))
    entry = forms.ChoiceField(label='Entries to be shared', choices=PartnerOpportunity.ENTRY_CHOICE, required=True, widget=forms.RadioSelect)
    no_of_entry = forms.IntegerField(label='No. of Entries', required=False)

    rewards = forms.CharField(label='Rewards/Prizes', required=False, widget=CKEditorWidget(attrs={'class': 'form-control'}))
    reward_card_1 = forms.CharField(label='Reward Card 1', required=True, widget=forms.Textarea(attrs={'class': 'form-control', 'style': 'width: 33%; height: 90px'}))
    term_and_cond = forms.CharField(label='Terms and Conditions', required=True, widget=CKEditorWidget(attrs={'class': 'form-control'}))
    travel_acc = forms.CharField(label='Travel & Accommodation', required=False)
    food = forms.ChoiceField(label='Food', required=False, widget=forms.RadioSelect, choices=PartnerOpportunity.FOOD_CHOICE)
    badge_association = forms.ChoiceField(label='Badge Association', required=False, widget=forms.RadioSelect, choices=PartnerOpportunity.BADGE_ASSOCIATION)
    badge_image = forms.ImageField(label='Badge Image', required=False)
    badge_name = forms.CharField(label='Badge Name', required=False)

    submission = forms.ChoiceField(label='Submission', choices=[('songdew', 'Songdew'), ('google_form', 'Google Form')], required=True, widget=forms.RadioSelect)
    link_url_box = forms.CharField(label='Form Link', required=False)
    submission_type = forms.ChoiceField(label='Submission Type', choices=PartnerOpportunity.SUBMISSION_TYPE, required=False, widget=forms.RadioSelect)
    opportunity_managed_type = forms.ChoiceField(label='Managed Type', choices=PartnerOpportunity.OPPORTUNITY_MANAGED_TYPE, required=False, widget=forms.RadioSelect)
    bio_to_complete = forms.ChoiceField(label='Should profile be completed', choices=PartnerOpportunity.BIO_COMPLETED_CHOICE, required=False, widget=forms.RadioSelect)
    opportunity_content_type = forms.ChoiceField(label='Content Type', choices=PartnerOpportunity.OPPORTUNITY_CONTENT_TYPES_CHOICE, required=False, widget=forms.RadioSelect)
    audio_to_part_of_profile = forms.ChoiceField(label='Should profile have songs', choices=PartnerOpportunity.AUDIO_CHOICE, required=False, widget=forms.RadioSelect)
    video_to_part_of_profile = forms.ChoiceField(label='Should profile have videos', choices=PartnerOpportunity.VIDEO_CHOICE, required=False, widget=forms.RadioSelect)
    min_num_tracks_required = forms.IntegerField(label='Minimum Number of Tracks Required', required=False)
    min_num_videos_required = forms.IntegerField(label='Minimum Number of Videos Required', required=False)
    mode_of_applying = forms.ChoiceField(label='Mode of Applying', choices=PartnerOpportunity.APPLYING_CHOICE, required=False, widget=forms.RadioSelect)

    sms_text = forms.CharField(label='SMS Text', required=False)
    success_message = forms.CharField(label='Success Message', required=True, widget=CKEditorWidget(attrs={'class': 'form-control'}))

    class Meta:
        model = PartnerOpportunity
        fields = (
            'title', 'is_prime', 'radio_agreement_required', 'opportunity_types_choice', 'opportunity_venue', 'opportunity_city', 'opportunity_gig_starting_date', 'opportunity_gig_enter_time', 'opportunity_category', 'request_invitation', 'opportunity_descrip', 'tile_image', 'contest_image_path', 'image_path_1', 'image_path_2', 'image_path_3', 'last_date_application', 'is_upcoming_opportunity', 'remove_from_listing',
            'level', 'min_age', 'max_age', 'artist_type', 'genre_of_bands', 'opportunity_language',
            'partners_name', 'partners_email', 'about_partner', 'entry', 'no_of_entry',
            'rewards', 'reward_card_1', 'term_and_cond', 'travel_acc', 'food', 'badge_association', 'badge_name', 'badge_image',
            'submission', 'link_url_box', 'submission_type', 'opportunity_managed_type', 'bio_to_complete', 'opportunity_content_type', 'audio_to_part_of_profile', 'video_to_part_of_profile', 'min_num_tracks_required', 'min_num_videos_required', 'mode_of_applying',
            'sms_text', 'success_message'
        )
        required_fields = {
            'title': 'Title', 'opportunity_types_choice': 'Opportunity Types Choice', 'opportunity_category': 'Opportunity Category', 'opportunity_descrip': 'Opportunity Description', 'tile_image': 'Tile Image', 'last_date_application': 'Last date of application', 'level': 'Level', 'partners_name': 'Partners Name', 'partners_email': 'Partners Email', 'entry': 'Enteries to be shared', 'reward_card_1': 'Reward Card 1', 'term_and_cond': 'Terms and Conditions', 'submission': 'Submission', 'success_message': 'Success Message'
        }

    def __init__(self, *args, **kwargs):
        super(PartnerOpportunityAdminForm, self).__init__(*args, **kwargs)
        if self.instance and hasattr(self.instance, 'gallery'):
            gallery = self.instance.gallery
            self.fields['tile_image'].initial = gallery.tile_image
            self.fields['contest_image_path'].initial = gallery.contest_image_path
            self.fields['image_path_1'].initial = gallery.image_path_1
            self.fields['image_path_2'].initial = gallery.image_path_2
            self.fields['image_path_3'].initial = gallery.image_path_3
            self.initial['level'] = self.instance.level.split(',')
            self.initial['artist_type'] = self.instance.artist_type.split(',')
            self.initial['genre_of_bands'] = self.instance.genre_of_bands.split(',')
            self.initial['opportunity_language'] = self.instance.opportunity_language.split(',')
        if self.instance and hasattr(self.instance, 'badge'):
            badge = self.instance.badge
            self.fields['badge_image'].initial = badge.badge_image
            self.fields['badge_name'].initial = badge.badge_name

    def check_required_fields(self):
        for field, label in self.Meta.required_fields.items():
            if not self.cleaned_data.get(field):
                raise forms.ValidationError("{} is required field.".format(label))

    def clean(self):
        # self.check_required_fields()

        print('cleaning')
        if self.cleaned_data.get("opportunity_types_choice") == 'live_gig':
            if self.cleaned_data.get("opportunity_gig_starting_date") == '':
                raise forms.ValidationError("Gig Starting Date is required field.")
            if self.cleaned_data.get("opportunity_gig_enter_time") == '':
                raise forms.ValidationError("Gig Enter Time is required field.")
            if self.cleaned_data.get("opportunity_venue") == '':
                raise forms.ValidationError("Venue is required field.")
            if self.cleaned_data.get("opportunity_city") == '':
                raise forms.ValidationError("City is required field.")
        else:
            self.cleaned_data['opportunity_gig_starting_date'] = None
            self.cleaned_data['opportunity_gig_enter_time'] = None
            self.cleaned_data['opportunity_venue'] = None
            self.cleaned_data['opportunity_city'] = None

        if self.cleaned_data.get("opportunity_category") == 'invite':
            if self.cleaned_data.get("request_invitation") == '':
                raise forms.ValidationError("Request Invite is required field.")
        else:
            self.cleaned_data['request_invitation'] = None

        if self.cleaned_data.get("entry") == 'shortlisted_entries':
            if self.cleaned_data.get("no_of_entry") == '':
                raise forms.ValidationError("Number of Entries is required field.")
        else:
            self.cleaned_data['no_of_entry'] = None

        if self.cleaned_data.get("badge_association") == 'yes':
            if self.cleaned_data.get("badge_image") == '':
                raise forms.ValidationError("Badge Image is required field.")
            if self.cleaned_data.get("badge_name") == '':
                raise forms.ValidationError("Badge Name is required field.")
        else:
            self.cleaned_data['badge_image'] = None
            self.cleaned_data['badge_name'] = None

        if self.cleaned_data.get("submission") == 'google_form':
            if self.cleaned_data.get("link_url_box") == '':
                raise forms.ValidationError("Form Link is required field.")
            self.cleaned_data['submission_type'] = None
            self.cleaned_data['opportunity_managed_type'] = None
            self.cleaned_data['bio_to_complete'] = None
            self.cleaned_data['opportunity_content_type'] = None
            self.cleaned_data['audio_to_part_of_profile'] = None
            self.cleaned_data['video_to_part_of_profile'] = None
            self.cleaned_data['min_num_tracks_required'] = 0
            self.cleaned_data['min_num_videos_required'] = 0
            self.cleaned_data['mode_of_applying'] = None
        else:
            self.cleaned_data['link_url_box'] = None
            if self.cleaned_data.get("submission_type") == '':
                raise forms.ValidationError("Submission Type is required field.")
            if self.cleaned_data.get("opportunity_managed_type") == '':
                raise forms.ValidationError("Managed Type is required field.")
            if self.cleaned_data.get("bio_to_complete") == '':
                raise forms.ValidationError("Bio to Complete is required field.")
            if self.cleaned_data.get("audio_to_part_of_profile") == '':
                raise forms.ValidationError("Profile Have Songs is required field.")
            if self.cleaned_data.get("video_to_part_of_profile") == '':
                raise forms.ValidationError("Profile Have Videos is required field.")
            if self.cleaned_data.get("mode_of_applying") == '':
                raise forms.ValidationError("Response Required is required field.")
            if self.cleaned_data.get("opportunity_managed_type") == 'artist_managed':
                if self.cleaned_data.get("opportunity_content_type") == '':
                    raise forms.ValidationError("Opportunity Content Type is required field.")
            else:
                self.cleaned_data['opportunity_content_type'] = None
            if self.cleaned_data.get("audio_to_part_of_profile") == 'yes':
                if self.cleaned_data.get("min_num_tracks_required") == '':
                    raise forms.ValidationError("Minimum Number of Tracks is required field.")
            else:
                self.cleaned_data['min_num_tracks_required'] = None
            if self.cleaned_data.get("video_to_part_of_profile") == 'yes':
                if self.cleaned_data.get("min_num_videos_required") == '':
                    raise forms.ValidationError("Minimum Number of Videos is required field.")
            else:
                self.cleaned_data['min_num_videos_required'] = None


class PartnerOpportunitySubmissionAdminForm(forms.ModelForm):
    name = forms.CharField(label='Name', required=True)
    mobile = forms.CharField(label='Mobile Number', required=True)
    email = forms.CharField(label='Email', required=True)
    partner_domain = forms.ChoiceField(choices=PartnerOpportunitySubmission.DOMAIN_CHOICES, widget=forms.RadioSelect, label='Who do you represent?', required=True)
    representee_name = forms.CharField(label='Name of the Representee', required=True)

    opp_title = forms.CharField(label='Opportunity Title', required=True)
    opp_description = forms.CharField(widget=forms.Textarea(attrs={'class': 'form-control', 'style': 'width: 33%; height: 90px'}), label='Describe the opportunity', required=True)
    # opp_logo = forms.ImageField(label='Opportunity Logo', required=True)
    type_of_artist_or_content_required = forms.CharField(label='Type of Artist / Content Required', required=True)
    rewards = forms.CharField(label='Rewards', required=True)
    num_of_artists_required = forms.IntegerField(label='Number of Artists Required', required=True, min_value=1, max_value=100000)
