from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .serializers import PartnerOpportunitySerializer
from .models import PartnerOpportunity, PartnerOpportunityBadge, PartnerOpportunityGallery


# @login_required(login_url='/administrator/')
# @permission_required('opportunity.view_partneropportunity',raise_exception=True)
@api_view(['GET'])
def get_partner_opportunity(request, opportunity_id):
    """
    This function is used to get a specific partner opportunity by ID.
    :param request: Request Object
    :param opportunity_id: Opportunity ID
    :return: JSON Response
    """
    try:
        partner_opportunity = PartnerOpportunity.objects.get(id=opportunity_id)
        serializer = PartnerOpportunitySerializer(partner_opportunity)
        return Response(serializer.data, status=status.HTTP_200_OK)

    except PartnerOpportunity.DoesNotExist:
        return Response({'message': 'Opportunity not found.'}, status=status.HTTP_404_NOT_FOUND)

    except Exception as e:
        return Response({'message': str(e)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
def update_partner_opportunity(request, opportunity_id):
    try:
        partner_opportunity = PartnerOpportunity.objects.get(id=opportunity_id)

        # Create mutable copy of request data
        data = request.POST.copy()

        if 'tile_image' in request.FILES:
            data['tile_image'] = request.FILES['tile_image']
        if 'contest_image_path' in request.FILES:
            data['contest_image_path'] = request.FILES['contest_image_path']
        if 'image_path_1' in request.FILES:
            data['image_path_1'] = request.FILES['image_path_1']
        if 'image_path_2' in request.FILES:
            data['image_path_2'] = request.FILES['image_path_2']
        if 'image_path_3' in request.FILES:
            data['image_path_3'] = request.FILES['image_path_3']
        if 'badge_image' in request.FILES:
            data['badge_image'] = request.FILES['badge_image']

        gallery_data = {
            'tile_image': partner_opportunity.gallery.tile_image if data['tile_image'] == '' else data['tile_image'],
            'contest_image_path': partner_opportunity.gallery.contest_image_path if data['contest_image_path'] == '' else data['contest_image_path'],
            'image_path_1': partner_opportunity.gallery.image_path_1 if data['image_path_1'] == '' else data['image_path_1'],
            'image_path_2': partner_opportunity.gallery.image_path_2 if data['image_path_2'] == '' else data['image_path_2'],
            'image_path_3': partner_opportunity.gallery.image_path_3 if data['image_path_3'] == '' else data['image_path_3'],
        }

        badge_data = {}
        if partner_opportunity.badge_association == 'yes':
            badge_data = {
                'badge_image': partner_opportunity.badge.badge_image if partner_opportunity.badge.badge_image else '',
                'badge_name': partner_opportunity.badge.badge_name if partner_opportunity.badge.badge_name else '',
            }

        if 'badge_association' in data and data['badge_association'] == 'yes':
            if 'badge_image' in data and data['badge_image'] is not '':
                badge_data['badge_image'] = data['badge_image']
            badge_data['badge_name'] = data['badge_name']

        data['gallery'] = gallery_data
        data['badge'] = badge_data

        print("Gallery data:", gallery_data)
        print("Badge data:", badge_data)

        PartnerOpportunityGallery.objects.update_or_create(
            opportunity=partner_opportunity,  # Ensure this is unique/primary key
            defaults=gallery_data
        )

        if badge_data:
            PartnerOpportunityBadge.objects.update_or_create(
                opportunity=partner_opportunity,  # Ensure this is unique/primary key
                defaults=badge_data
            )

        serializer = PartnerOpportunitySerializer(partner_opportunity, data=data)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)

        print("Validation errors:", serializer.errors)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    except PartnerOpportunity.DoesNotExist:
        print('Opportunity not found.')
        return Response({'message': 'Opportunity not found.'}, status=status.HTTP_404_NOT_FOUND)

    except Exception as e:
        print('Exception:', str(e))
        return Response({'message': str(e)}, status=status.HTTP_400_BAD_REQUEST)

