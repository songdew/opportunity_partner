from rest_framework.serializers import ModelSerializer
from .models import PartnerOpportunity, PartnerOpportunityBadge, PartnerOpportunityGallery


class PartnerOpportunityGallerySerializer(ModelSerializer):
    class Meta:
        model = PartnerOpportunityGallery
        fields = ['tile_image', 'contest_image_path', 'image_path_1', 'image_path_2', 'image_path_3']


class PartnerOpportunityBadgeSerializer(ModelSerializer):
    class Meta:
        model = PartnerOpportunityBadge
        fields = ['badge_image', 'badge_name']


class PartnerOpportunitySerializer(ModelSerializer):
    gallery = PartnerOpportunityGallerySerializer(required=False)
    badge = PartnerOpportunityBadgeSerializer(required=False)

    class Meta:
        model = PartnerOpportunity
        fields = (
            'id', 'title', 'is_prime', 'radio_agreement_required', 'opportunity_types_choice', 'opportunity_venue', 'opportunity_city', 'opportunity_gig_starting_date', 'opportunity_gig_enter_time', 'opportunity_category', 'request_invitation', 'opportunity_descrip', 'gallery',
            'last_date_application', 'is_upcoming_opportunity', 'remove_from_listing',
            'level', 'min_age', 'max_age', 'artist_type', 'genre_of_bands', 'opportunity_language',
            'partners_name', 'partners_email', 'about_partner', 'entry', 'no_of_entry',
            'rewards', 'reward_card_1', 'term_and_cond', 'travel_acc', 'food', 'badge_association', 'badge',
            'link_url_box', 'submission_type', 'opportunity_managed_type', 'bio_to_complete', 'opportunity_content_type', 'audio_to_part_of_profile', 'video_to_part_of_profile', 'min_num_tracks_required', 'min_num_videos_required', 'mode_of_applying', 'sms_text', 'success_message',
            'partner_user'
        )
