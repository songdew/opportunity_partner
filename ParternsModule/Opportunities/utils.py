import os
from django.core.exceptions import ValidationError


def validate_image_file_extension(value):
    ext = os.path.splitext(value.name)[1]  # [0] returns path+filename
    valid_extensions = ['.jpeg', '.jpg', '.png', '.gif']
    if not ext.lower() in valid_extensions:
        raise ValidationError(u'Unsupported file extension.')


def partner_logo_image_path(instance, filename):
    return 'opportunities/opportunity_{0}/partner_logo/{1}'.format(instance.id, filename)


def opp_tile_image_path(instance, filename):
    return 'opportunities/opportunity_{0}/tile/{1}'.format(instance.id, filename)


def opportunity_gallery_directory_path(instance, filename):
    return 'opportunities/{0}/gallery/{1}'.format(instance.opportunity.id, filename)


def opportunity_image_directory_path(instance, filename):
    return 'opportunities/{0}/{1}'.format(instance.opportunity.id, filename)


def partner_opportunity_submission_directory_path(instance, filename):
    return 'partner_opportunity_submission/{0}/submissions/{1}'.format(instance.id, filename)


def opportunity_badge_directory_path(instance, filename):
    return 'opportunities/{0}/badge/{1}'.format(instance.opportunity.id, filename)


def user_song_directory_path(instance, filename):
    return '{0}/tracks/{1}'.format(instance.user_id, filename)


def user_original_song_directory_path(instance, filename):
    return '{0}/original_tracks/{1}'.format(instance.user_id, filename)


def validate_audio_file_extension(value):
    ext = os.path.splitext(value.name)[1]  # [0] returns path+filename
    valid_extensions = ['.mp3', '.aac', '.wav','.flac']
    if not ext.lower() in valid_extensions:
        raise ValidationError(u'Unsupported file extension.')


def user_song_album_art_directory_path(instance, filename):
    #
    return '{0}/tracks/images/{1}'.format(instance.user_id, filename)


def user_video_directory_path(instance, filename):
    #
    return '{0}/videos/{1}'.format(instance.user_id, filename)


def validate_video_file_extension(value):
    ext = os.path.splitext(value.name)[1]  # [0] returns path+filename
    valid_extensions = ['.mp4', '.mpeg']
    if not ext.lower() in valid_extensions:
        raise ValidationError(u'Unsupported file extension.')


def user_cover_directory_path(instance, filename):
    return '{0}/tracks/{1}'.format(instance.user_id, filename)


def user_profile_directory_path(instance, filename):
    return '{0}/tracks/{1}'.format(instance.user_id, filename)
