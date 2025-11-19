import datetime
import requests

from django.contrib import admin, messages
from django.contrib.auth import authenticate, login as auth_login
from django.core.exceptions import ObjectDoesNotExist
from django.utils.translation import gettext as _
from django.http import HttpRequest, HttpResponseRedirect, JsonResponse
from django.urls import reverse, path
from django.template.response import TemplateResponse
from django.shortcuts import redirect, render, get_object_or_404
from django import forms

from .forms import PartnerOpportunitySubmissionAdminForm
from .models import Opportunity, OpportunityApplied, OpportunityAppliedTracks, OpportunityAppliedVideos, PartnerOpportunitySubmission


class LoginForm(forms.Form):
    username = forms.CharField(label='Username', max_length=254)
    password = forms.CharField(label='Password', widget=forms.PasswordInput)


class CustomPartnerAdminSite(admin.AdminSite):
    """
    This class overrides the default Django admin site to provide a custom admin site for the partner users.
    Here, the index, login, logout templates are overridden to provide a custom look and feel.
    """
    index_template = 'admin_template/index.html'
    logout_template = 'admin_template/logged_out.html'
    login_template = 'admin_template/login.html'
    site_header = 'Login To Your Account'

    def has_permission(self, request):
        return request.user.is_authenticated and request.user.is_partner and request.user.is_active

    def index(self, request, extra_context=None):
        """
        This method initially extracts the search query from the request if present and then filters the opportunities
        based on the search else returns the appropriate amount of the data embedded into the template.
        """
        search_query = request.GET.get('search', '')
        # filter_value = request.GET.get('filter', 'all')

        if request.user.is_partner:
            partner_opportunities = PartnerOpportunitySubmission.objects.filter(partner_user=request.user).order_by('-created_date')
        elif request.user.is_superuser:
            partner_opportunities = Opportunity.objects.all()
        else:
            partner_opportunities = Opportunity.objects.none()

        if search_query:
            partner_opportunities = partner_opportunities.filter(opp_title__icontains=search_query)

        # if filter_value == 'accepted':
        #     partner_opportunities = partner_opportunities.filter(status='accepted')
        # elif filter_value == 'rejected':
        #     partner_opportunities = partner_opportunities.filter(status='rejected')
        # elif filter_value == 'pending':
        #     partner_opportunities = partner_opportunities.filter(status='pending')
        # elif filter_value == 'live':
        #     partner_opportunities = partner_opportunities.filter(status='accepted').filter(opportunity__is_published=True)
        # elif filter_value == 'open':
        #     partner_opportunities = partner_opportunities.filter(status='accepted').filter(opportunity__status=True)
        # elif filter_value == 'closed':
        #     partner_opportunities = partner_opportunities.filter(status='accepted').filter(opportunity__status=False)

        data_count = []

        for opportunity in partner_opportunities:
            if opportunity.status == 'accepted':
                if opportunity.opportunity is not None:
                    if opportunity.opportunity.mode_of_applying == 'upload tracks' or opportunity.opportunity.mode_of_applying == 'Upload Tracks':
                        data_count.append(str(OpportunityAppliedTracks.objects.filter(opportunity=opportunity.opportunity).count()) + ' Participants')
                    elif opportunity.opportunity.mode_of_applying == 'upload videos' or opportunity.opportunity.mode_of_applying == 'Upload Videos':
                        data_count.append(str(OpportunityAppliedVideos.objects.filter(opportunity=opportunity.opportunity).count()) + ' Participants')
                    elif opportunity.opportunity.mode_of_applying == 'only confirmation':
                        data_count.append(str(OpportunityApplied.objects.filter(oppor=opportunity.opportunity, is_completed=True).count()) + ' Participants')
                else:
                    data_count.append('')
            else:
                data_count.append('')

        context = {
            **self.each_context(request),
            'title': 'Dashboard',
            'opportunities': partner_opportunities,
            'username': request.user.username,
            'data_count': data_count,
            'show_search_bar': True,
            # 'filter_value': filter_value,
            'search_query': search_query,
            'search_query_present': True if search_query else False,
            'index_page': True
        }
        return TemplateResponse(request, self.index_template, context)

    def login(self, request, extra_context=None):
        """
        Custom login method to handle login form submission, print username and password.
        """
        if request.method == 'POST':
            print('inside post')
            form = LoginForm(data=request.POST)
            if form.is_valid():
                username = form.cleaned_data.get('username')
                password = form.cleaned_data.get('password')

                user = authenticate(request, username=username, password=password)

                if user is not None:
                    # Log in the user and redirect to the admin index page
                    auth_login(request, user)
                    return redirect(reverse('partner_admin:index'))
                else:
                    form.add_error(None, _("Please enter a correct username and password."))
        else:
            form = LoginForm()

        context = {
            **self.each_context(request),
            'form': form,
            'title': 'Log In',
            **(extra_context or {}),
        }
        return render(request, self.login_template, context)


partner_admin_site = CustomPartnerAdminSite(name='partner_admin') # Creating an instance of the custom partner admin site



class PartnerOpportunityAdmin(admin.ModelAdmin):
    """
    This class is responsible for the admin panel of the Opportunity model.
    Here, we override the add, change and delete confirmation views to provide a custom look and feel to the admin panel.
    """

    # model = PartnerOpportunity
    # form = PartnerOpportunityAdminForm
    # add_form_template = 'admin_template/add_opportunity.html'
    # change_form_template = 'admin_template/change_opportunity.html'
    model = PartnerOpportunitySubmission
    form = PartnerOpportunitySubmissionAdminForm
    add_form_template = 'admin_template/add_opportunity.html'
    change_form_template = 'admin_template/change_partner_opportunity.html'
    delete_confirmation_template = 'admin_template/delete_opportunity_confirmation.html'
    # list_display = ['title', 'published_date', 'status']
    # list_filter = ['created_date', 'updated_date',]
    # search_fields = ['title', 'description', 'partner']
    # radio_fields = {
    #     'opportunity_types_choice': admin.HORIZONTAL,
    #     'opportunity_category': admin.HORIZONTAL,
    #     'request_invitation': admin.HORIZONTAL,
    #     'is_upcoming_opportunity': admin.HORIZONTAL,
    #     'entry': admin.HORIZONTAL,
    #     'food': admin.HORIZONTAL,
    #     'badge_association': admin.HORIZONTAL,
    #     'submission_type': admin.HORIZONTAL,
    #     'opportunity_managed_type': admin.HORIZONTAL,
    #     'bio_to_complete': admin.HORIZONTAL,
    #     'opportunity_content_type': admin.HORIZONTAL,
    #     'audio_to_part_of_profile': admin.HORIZONTAL,
    #     'video_to_part_of_profile': admin.HORIZONTAL,
    #     'mode_of_applying': admin.HORIZONTAL,
    # }

    fieldsets = (
        ('Partner Details', {
            'fields': ('name', 'mobile', 'email', 'partner_domain', 'representee_name')
        }),
        ('Opportunity Details', {
            'fields': ('opp_title', 'opp_description', 'type_of_artist_or_content_required', 'rewards', 'num_of_artists_required')
        })
    )

    def render_change_form(self, request, context, *args, **kwargs):
        response = super().render_change_form(request, context, *args, **kwargs)
        return response

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        return qs.filter(partner_user=request.user)

    def add_view(self, request, form_url='', extra_context=None):
        extra_context = extra_context or {}
        extra_context['is_add'] = True
        return super(PartnerOpportunityAdmin, self).add_view(request, form_url, extra_context=extra_context)

    def change_view(self, request, object_id, form_url='', extra_context=None):
        extra_context = extra_context or {}
        extra_context['is_add'] = False
        return super(PartnerOpportunityAdmin, self).change_view(request, object_id, form_url, extra_context=extra_context)

    def response_add(self, request, obj, post_url_continue=None):
        return HttpResponseRedirect(reverse('admin:index'))

    def response_change(self, request, obj):
        return HttpResponseRedirect(reverse('admin:index'))

    def response_delete(self, request, obj_display: str, obj_id: int):
        return HttpResponseRedirect(reverse('admin:index'))

    def delete_partner_opp(request, opportunity_id: int):
        partner_opp_to_delete = get_object_or_404(PartnerOpportunitySubmission, id=opportunity_id)
        if request.user == partner_opp_to_delete.partner_user and partner_opp_to_delete.status != 'accept':
            partner_opp_to_delete.delete()
            return HttpResponseRedirect(reverse('admin:index'))
        return HttpResponseRedirect(reverse('admin:index'))

    def make_opportunity_live(request, opportunity_id: int):
        opportunity = get_object_or_404(PartnerOpportunitySubmission, id=opportunity_id)
        if opportunity.status == 'accepted' and opportunity.opportunity.is_published is False:
            opportunity.opportunity.is_published = True
            opportunity.opportunity.published_date = datetime.datetime.now()
            opportunity.opportunity.save()
        return HttpResponseRedirect(reverse('admin:index'))

    # def save_model(self, request: HttpRequest, obj: PartnerOpportunity, form: Any, change: bool) -> None:
    #     print('inside save model')
    #
    #     if 'level' in form.cleaned_data:
    #         obj.level = ','.join(form.cleaned_data['level'])
    #
    #     if 'artist_type' in form.cleaned_data:
    #         if form.cleaned_data['artist_type'] == []:
    #             obj.artist_type = 'All'
    #         else:
    #             obj.artist_type = ','.join(form.cleaned_data['artist_type'])
    #
    #     if 'genre_of_bands' in form.cleaned_data:
    #         if form.cleaned_data['genre_of_bands'] == []:
    #             obj.genre_of_bands = 'All'
    #         else:
    #             obj.genre_of_bands = ','.join(form.cleaned_data['genre_of_bands'])
    #
    #     if 'opportunity_language' in form.cleaned_data:
    #         if form.cleaned_data['opportunity_language'] == []:
    #             obj.opportunity_language = 'All'
    #         else:
    #             obj.opportunity_language = ','.join(form.cleaned_data['opportunity_language'])
    #
    #     print('opportunity_language:', obj.opportunity_language)
    #
    #     if not change:
    #         obj.partner_user = request.user
    #         obj.save()
    #
    #         gallery_obj = PartnerOpportunityGallery.objects.create(opportunity=obj)
    #         for field in ['tile_image', 'contest_image_path', 'image_path_1', 'image_path_2', 'image_path_3', 'image_path_4', 'image_path_5']:
    #             file = form.cleaned_data.get(field, None)
    #             setattr(gallery_obj, field, file)
    #         gallery_obj.save()
    #
    #         badge_image = form.cleaned_data.get('badge_image', None)
    #         if badge_image:
    #             badge_obj = PartnerOpportunityBadge.objects.create(opportunity=obj)
    #             badge_obj.badge_image = badge_image
    #             badge_obj.badge_name = request.POST.get('badge_name', '')
    #             badge_obj.save()
    #
    #     else:
    #         try:
    #             post = PartnerOpportunity.objects.get(id=obj.id)
    #             for attr, value in vars(obj).items():
    #                 setattr(post, attr, value)
    #             post.updated_date = timezone.now()
    #             post.save()
    #
    #             gallery_obj, _ = PartnerOpportunityGallery.objects.get_or_create(opportunity=obj)
    #             for field in ['tile_image', 'contest_image_path', 'image_path_1', 'image_path_2', 'image_path_3',
    #                           'image_path_4', 'image_path_5']:
    #                 file = form.cleaned_data.get(field, None)
    #                 if file:
    #                     setattr(gallery_obj, field, file)
    #                 elif request.POST.get(f'{field}_clear') == 'on':
    #                     setattr(gallery_obj, field, None)
    #             gallery_obj.save()
    #
    #             # Handle OpportunityBadge updates
    #             badge_obj, _ = PartnerOpportunityBadge.objects.get_or_create(opportunity=obj)
    #             badge_image = form.cleaned_data.get('badge_image', None)
    #             badge_name = request.POST.get('badge_name', '')
    #             if badge_image:
    #                 badge_obj.badge_image = badge_image
    #                 badge_obj.badge_name = badge_name
    #             badge_obj.save()
    #
    #             if obj.is_upcoming_opportunity and not request.POST.get('is_upcoming_opportunity'):
    #                 obj.created_date = timezone.now()
    #                 obj.save()
    #
    #         except ObjectDoesNotExist:
    #             self.message_user(request, "Error: Opportunity does not exist.", level=messages.ERROR)
    #             return

    def save_model(self, request: HttpRequest, obj: PartnerOpportunitySubmission, form: PartnerOpportunitySubmissionAdminForm, change: bool):
        if not change:
            obj.partner_user = request.user
            obj.save()
        else:
            try:
                submission = PartnerOpportunitySubmission.objects.get(id=obj.id)
                for attr, value in vars(obj).items():
                    setattr(submission, attr, value)

                submission.save()
            except ObjectDoesNotExist:
                self.message_user(request, "Error: Opportunity does not exist.", level=messages.ERROR)
                return


class OpportunityAppliedAdmin(admin.ModelAdmin):
    """
    This class is responsible for the admin panel of the OpportunityApplied model.
    Here, we override the list view of the model. Also, here we have custom views related to the model i.e.
    view_submission_details, view_opportunity_participants, update_opportunity_status, set_winner_opportunity.
    """

    change_list_template = "admin_template/list_opportunity_participants2.html"
    list_display = ['user', 'oppor', 'created_date', 'is_shortlisted', 'is_winner']
    list_filter = ['is_shortlisted', 'is_winner']
    search_fields = ['user__name', 'oppor__title']
    readonly_fields = ['shortlisted_date', 'winner_announced_date']

    # def get_queryset(self, request):
    #     qs = super().get_queryset(request)
    #     if request.user.is_superuser:
    #         return qs
    #     return qs.filter(oppor__creator=request.user)

    # def changelist_view(self, request, extra_context=None):
    #     search_query = request.GET.get('search', '')
    #     filter_value = request.GET.get('filter', 'all')
    #     opportunity_id = request.GET.get('oppor__id')
    #     opportunity = get_object_or_404(Opportunity, id=opportunity_id)
    #     applied_entries = None
    #
    #     if request.user.is_partner and opportunity.user == request.user:
    #         media = None
    #         if opportunity.mode_of_applying == 'upload_track':
    #             applied_entries = opportunity.applied_tracks.all()
    #             media = 'Track'
    #         elif opportunity.mode_of_applying == 'upload_video':
    #             applied_entries = opportunity.applied_videos.all()
    #             media = 'Video'
    #         else:
    #             applied_entries = opportunity.applieds.all()
    #
    #         if filter_value == 'shortlisted':
    #             applied_entries = applied_entries.filter(is_shortlisted=True)
    #         elif filter_value == 'rejected':
    #             applied_entries = applied_entries.filter(is_shortlisted=False)
    #         elif filter_value == 'winner':
    #             applied_entries = applied_entries.filter(is_winning_entry=True)
    #         elif filter_value == 'undecided':
    #             applied_entries = applied_entries.filter(is_shortlisted=None, is_winning_entry=None)
    #
    #         if search_query:
    #             if media == 'Track':
    #                 applied_entries = applied_entries.filter(
    #                     Q(user__username__icontains=search_query) |
    #                     Q(song_id__title__icontains=search_query)
    #                 )
    #             elif media == 'Video':
    #                 applied_entries = applied_entries.filter(
    #                     Q(user__username__icontains=search_query) |
    #                     Q(video_id__title__icontains=search_query)
    #                 )
    #             else:
    #                 applied_entries = applied_entries.filter(
    #                     Q(user__username__icontains=search_query)
    #                 ).distinct()
    #     else:
    #         return redirect('admin:index')
    #
    #     each_context = partner_admin_site.each_context(request)
    #
    #     context = {
    #         **each_context,
    #         'opportunity': opportunity,
    #         'participants': applied_entries,
    #         'media': media,
    #         'filter_value': filter_value,
    #         'show_search_bar': True,
    #         'view_participant_page': True,
    #         'search_query': search_query,
    #         'search_query_present': True if search_query else False,
    #     }
    #     return render(request, 'admin_template/list_opportunity_participants.html', context)

    def changelist_view(self, request, extra_context=None):
        template_name = 'admin_template/list_opportunity_participants2.html'

        try:
            opportunity_id = request.GET.get('oppor__id')
            filter_value = request.GET.get('filter', 'all')
            search_query = request.GET.get('search', '')

            opportunity = get_object_or_404(Opportunity, id=opportunity_id)
            opportunity_applied_list = OpportunityApplied.objects.prefetch_related(
                                                                                   'oppor', 'user',
                                                                                   'user__user_applied_tracks',
                                                                                   'user__user_applied_videos'
                                                                                  ).filter(
                                                                                    oppor=opportunity_id, is_completed=True
                                                                                  ).order_by('-created_date')


            if opportunity.mode_of_applying == 'upload tracks' or opportunity.mode_of_applying == 'Upload Tracks':
                media = 'Track'
            elif opportunity.mode_of_applying == 'upload videos' or opportunity.mode_of_applying == 'Upload Videos':
                media = 'Video'
            elif opportunity.mode_of_applying == 'only confirmation':
                media = None


            if media is not None:
                participants_with_media_list = []

                for entry in opportunity_applied_list:
                    tracks = entry.user.user_applied_tracks.filter(opportunity=opportunity_id, song_id__status=True)
                    videos = entry.user.user_applied_videos.filter(opportunity=opportunity_id, video_id__status=True)

                    if media == 'Track':
                        if tracks.exists():
                            for track in tracks:
                                participants_with_media_list.append([entry, [track], videos])
                        else:
                            participants_with_media_list.append([entry, tracks, videos])
                    elif media == 'Video':
                        if videos.exists():
                            for video in videos:
                                participants_with_media_list.append([entry, tracks, [video]])
                        else:
                            participants_with_media_list.append([entry, tracks, videos])

                if media == 'Video':
                    for data in participants_with_media_list:
                        url = "https://sdapi.songdew.com/apis/video/?slug_uservideo={}".format(data[2][0].video_id.slug_uservideo)
                        response = requests.request("GET", url).json()
                        data[2].append(response['result']['img_120x90'])
            else:
                participants_with_media_list = [
                                                    [
                                                        entry,
                                                        entry.user.user_applied_tracks.filter(opportunity=opportunity_id, song_id__status=True),
                                                        entry.user.user_applied_videos.filter(opportunity=opportunity_id, video_id__status=True),
                                                    ]
                                                    for entry in opportunity_applied_list
                                                ]

            if filter_value != 'all':
                filtered_list = []
                if media is None:
                    if filter_value == 'shortlisted':
                        for participant_data in participants_with_media_list:
                            if participant_data[0].is_shortlisted:
                                filtered_list.append(participant_data)
                    elif filter_value == 'rejected':
                        for participant_data in participants_with_media_list:
                            if participant_data[0].is_shortlisted is False:
                                filtered_list.append(participant_data)
                    elif filter_value == 'winner':
                        for participant_data in participants_with_media_list:
                            if participant_data[0].is_winner:
                                filtered_list.append(participant_data)
                    elif filter_value == 'undecided':
                        for participant_data in participants_with_media_list:
                            if participant_data[0].is_shortlisted is None:
                                filtered_list.append(participant_data)
                elif media == 'Track':
                    if filter_value == 'shortlisted':
                        for participant_data in participants_with_media_list:
                            if participant_data[1][0].is_shortlisted:
                                filtered_list.append(participant_data)
                    elif filter_value == 'rejected':
                        for participant_data in participants_with_media_list:
                            if participant_data[1][0].is_shortlisted is False:
                                filtered_list.append(participant_data)
                    elif filter_value == 'winner':
                        for participant_data in participants_with_media_list:
                            if participant_data[1][0].is_winning_entry:
                                filtered_list.append(participant_data)
                    elif filter_value == 'undecided':
                        for participant_data in participants_with_media_list:
                            if participant_data[1][0].is_shortlisted is None:
                                filtered_list.append(participant_data)
                elif media == 'Video':
                    if filter_value == 'shortlisted':
                        for participant_data in participants_with_media_list:
                            if participant_data[2][0].is_shortlisted:
                                filtered_list.append(participant_data)
                    elif filter_value == 'rejected':
                        for participant_data in participants_with_media_list:
                            if participant_data[2][0].is_shortlisted is False:
                                filtered_list.append(participant_data)
                    elif filter_value == 'winner':
                        for participant_data in participants_with_media_list:
                            if participant_data[2][0].is_winning_entry:
                                filtered_list.append(participant_data)
                    elif filter_value == 'undecided':
                        for participant_data in participants_with_media_list:
                            if participant_data[2][0].is_shortlisted is None:
                                filtered_list.append(participant_data)


                participants_with_media_list = filtered_list

            if search_query:
                filtered_list = []
                for participant_data in participants_with_media_list:
                    if media == 'Track':
                        if search_query.lower() in participant_data[0].user.username.lower():
                            filtered_list.append(participant_data)
                        elif search_query.lower() in participant_data[1][0].song_id.title.lower():
                            filtered_list.append(participant_data)
                    elif media == 'Video':
                        if search_query.lower() in participant_data[0].user.username.lower():
                            filtered_list.append(participant_data)
                        elif search_query.lower() in participant_data[2][0].video_id.title.lower():
                            filtered_list.append(participant_data)
                    else:
                        if search_query.lower() in participant_data[0].user.username.lower():
                            filtered_list.append(participant_data)

                participants_with_media_list = filtered_list

            each_context = partner_admin_site.each_context(request)
            context = {
                **each_context,
                'opportunity': opportunity,
                'participants_with_media_list': participants_with_media_list,
                'filter_value': filter_value,
                'show_search_bar': True,
                'view_participant_page': True,
                'search_query': search_query,
                'search_query_present': True if search_query else False,
                'media': media
            }

        except Exception as e:
            print(e)
            context = {}

        return render(request, template_name, context)

    def view_submission_details(request, pk, media):
        if media == 'Track':
            submission = OpportunityAppliedTracks.objects.get(id=pk)
        elif media == 'Video':
            submission = OpportunityAppliedVideos.objects.get(id=pk)

        each_context = partner_admin_site.each_context(request)

        context = {
            **each_context,
            'submission': submission,
            'media': media
        }
        return render(request, 'admin_template/view_submission_details.html', context)

    def view_opportunity_participants(request, opportunity_id):
        return redirect(reverse('partner_admin:Opportunities_opportunityapplied_changelist') + '?oppor__id={}'.format(opportunity_id))

    @staticmethod
    def update_opportunity_status(request, pk):
        if request.method == 'POST' and request.META.get('HTTP_X_REQUESTED_WITH') == 'XMLHttpRequest':
            selection = request.POST.get('selection')
            media = request.POST.get('media')
            print(media, selection)

            if media == 'Track':
                opportunity_applied = get_object_or_404(OpportunityAppliedTracks, pk=pk)
            elif media == 'Video':
                opportunity_applied = get_object_or_404(OpportunityAppliedVideos, pk=pk)
            elif media == 'None':
                opportunity_applied = get_object_or_404(OpportunityApplied, pk=pk)
                print(opportunity_applied)

            if selection == 'Accept':
                if opportunity_applied.is_shortlisted:
                    opportunity_applied.is_shortlisted = None
                else:
                    opportunity_applied.is_shortlisted = True
            elif selection == 'Reject':
                if opportunity_applied.is_shortlisted is False:
                    opportunity_applied.is_shortlisted = None
                else:
                    opportunity_applied.is_shortlisted = False

            opportunity_applied.save()
            return JsonResponse({'status': 'success'})

        return JsonResponse({'status': 'fail'}, status=400)

    def set_winner_opportunity(request):
        if request.method == 'POST' and request.is_ajax():
            participant_id = request.POST.get('participant_id')
            media = request.POST.get('media')

            if media == 'Track':
                opportunity_applied = get_object_or_404(OpportunityAppliedTracks, pk=participant_id)
                opportunity_applied.is_winning_entry = True
                opportunity_applied.save()
            elif media == 'Video':
                opportunity_applied = get_object_or_404(OpportunityAppliedVideos, pk=participant_id)
                opportunity_applied.is_winning_entry = True
                opportunity_applied.save()
            elif media == 'None':
                opportunity_applied = get_object_or_404(OpportunityApplied, pk=participant_id)
                opportunity_applied.is_winner = True
                opportunity_applied.save()

            return JsonResponse({'status': 'success'})
        return JsonResponse({'status': 'fail'}, status=400)


    @staticmethod
    def send_message_to_winner(request):
        try:
            if request.method == 'POST' and request.is_ajax():
                participant_id = request.POST.get('participant_id')
                opportunity_applied_id = request.POST.get('opportunity_applied_id')
                message = request.POST.get('message')

                opportunity_applied = OpportunityApplied.objects.get(id=opportunity_applied_id)
                if opportunity_applied.is_winner_mail_sent:
                    return JsonResponse({'status': 'fail'}, status=400)

                payload = {
                    'winner_participant_id': participant_id,
                    'opportunity_applied_id': opportunity_applied_id,
                    'message': message
                }

                print(payload)
                
                message_sent = requests.post(
                    'https://sdapi.songdew.com/apis/winner-message/',
                    data=payload
                )
                '''
                message_sent = requests.post(
                    'http://164.52.200.19:8088/apis/winner-message/',
                    data=payload
                )
                '''
                print(message_sent.status_code, opportunity_applied.is_winner_mail_sent)

                if message_sent.status_code == 200:
                    opportunity_applied.is_winner_mail_sent = True
                    opportunity_applied.save()

                    return JsonResponse({'status': 'success'}, status=200)
        except Exception as e:
            return JsonResponse({'status': 'fail', 'm':str(e)}, status=400)

        return JsonResponse({'status': 'fail'}, status=400)

    @staticmethod
    def shortlist_song(request):
        if request.method == "POST" and request.is_ajax():
            id_ = request.POST.get('song_id')
            data_type = request.POST.get('media')

            # print(id_, data_type)

            if data_type == 'track':
                track = OpportunityAppliedTracks.objects.get(id=id_)
                if track.is_shortlisted:
                    track.is_shortlisted = False
                else:
                    track.is_shortlisted = True
                track.save()
            elif data_type == 'video':
                video = OpportunityAppliedVideos.objects.get(id=id_)
                if not video.is_shortlisted:
                    video.is_shortlisted = True
                else:
                    video.is_shortlisted = False
                video.save()

            return JsonResponse({'status': 'success'}, status=200)
        return JsonResponse({'status': 'fail'}, status=400)

partner_admin_site.register(PartnerOpportunitySubmission, PartnerOpportunityAdmin)
partner_admin_site.register(OpportunityApplied, OpportunityAppliedAdmin)
partner_admin_site.register(OpportunityAppliedTracks)
partner_admin_site.register(OpportunityAppliedVideos)
