from django.urls import path

from .admin import partner_admin_site, OpportunityAppliedAdmin, PartnerOpportunityAdmin
from . import views


urlpatterns = [
    path('', partner_admin_site.urls, name='partner_admin'),
    path('opportunity/<int:opportunity_id>/participants/', partner_admin_site.admin_view(OpportunityAppliedAdmin.view_opportunity_participants), name='view_opportunity_participants'),
    path('update_opportunity_status/<int:pk>/', partner_admin_site.admin_view(OpportunityAppliedAdmin.update_opportunity_status), name='update_opportunity_status'),
    path('set_winner_opportunity/', partner_admin_site.admin_view(OpportunityAppliedAdmin.set_winner_opportunity), name='set_winner_opportunity'),
    path('opportunity/submission/<int:pk>/<str:media>', partner_admin_site.admin_view(OpportunityAppliedAdmin.view_submission_details), name='view_submission_details'),
    path('partneropportunity/<int:opportunity_id>/delete', PartnerOpportunityAdmin.delete_partner_opp, name='delete_opportunity'),
    path('partner-opportunity/<int:opportunity_id>', views.get_partner_opportunity, name='get_partner_opportunity'),
    path('partner-opportunity/<int:opportunity_id>/update', views.update_partner_opportunity, name='update_partner_opportunity'),
    path('partner-opportunity/<int:opportunity_id>/live', PartnerOpportunityAdmin.make_opportunity_live, name='make_opportunity_live'),
    path('partner-opportunity/send-message', partner_admin_site.admin_view(OpportunityAppliedAdmin.send_message_to_winner), name='send_message_to_winner'),
    path('shortlist_song/', partner_admin_site.admin_view(OpportunityAppliedAdmin.shortlist_song), name='shortlist_song'),
]