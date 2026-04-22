from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.db import transaction
from django.db.models import Count, Q
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .models import KBEntry, QueryLog
from .permissions import IsAdminUser
from .serializers import (
    AuthResponseSerializer,
    KBEntrySerializer,
    KBQueryRequestSerializer,
    KBQueryResponseSerializer,
    LoginSerializer,
    RegisterSerializer,
    UsageSummarySerializer,
)


def extract_serializer_detail(serializer):
    errors = serializer.errors
    if 'non_field_errors' in errors and errors['non_field_errors']:
        return str(errors['non_field_errors'][0])
    for value in errors.values():
        if isinstance(value, list) and value:
            return str(value[0])
        return str(value)
    return 'Invalid request data.'


def validate_payload(serializer_class, data):
    serializer = serializer_class(data=data)
    if not serializer.is_valid():
        return None, Response(
            {'detail': extract_serializer_detail(serializer)},
            status=status.HTTP_400_BAD_REQUEST,
        )
    return serializer, None


def build_auth_response(user, company):
    response_data = {
        'company_name': company.company_name,
        'access': str(RefreshToken.for_user(user).access_token),
        'api_key': company.api_key,
    }
    if user.email:
        response_data['email'] = user.email

    return response_data


def build_auth_response_output(user, company, username=None):
    response_data = build_auth_response(user, company)
    if username:
        response_data['username'] = username
    response_serializer = AuthResponseSerializer(response_data)
    return response_serializer.data


class RegisterView(APIView):
    authentication_classes = []
    permission_classes = []

    def post(self, request):
        serializer, error_response = validate_payload(RegisterSerializer, request.data)
        if error_response:
            return error_response

        username = serializer.validated_data['username']
        password = serializer.validated_data['password']
        company_name = serializer.validated_data['company_name']
        email = serializer.validated_data.get('email')

        if User.objects.filter(username=username).exists():
            return Response(
                {'detail': 'Username already exists.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = User.objects.create_user(
            username=username,
            password=password,
            email=email or '',
        )

        # Company is created by post_save signal; only enrich fields here.
        company = user.company
        company.company_name = company_name
        company.save(update_fields=['company_name'])

        response_data = build_auth_response_output(user, company, username=user.username)
        return Response(response_data, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    authentication_classes = []
    permission_classes = []

    def post(self, request):
        serializer, error_response = validate_payload(LoginSerializer, request.data)
        if error_response:
            return error_response

        username = serializer.validated_data['username']
        password = serializer.validated_data['password']

        user = authenticate(username=username, password=password)
        if user is None:
            return Response(
                {'detail': 'Invalid username or password.'},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        company = getattr(user, 'company', None)
        if company is None:
            return Response(
                {'detail': 'No company profile found for this user.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        response_data = build_auth_response_output(user, company)
        return Response(response_data, status=status.HTTP_200_OK)


class KBQueryView(APIView):
    def post(self, request):
        serializer, error_response = validate_payload(KBQueryRequestSerializer, request.data)
        if error_response:
            return error_response

        search_term = serializer.validated_data['search']

        company = getattr(request.user, 'company', None)
        if company is None:
            return Response(
                {'detail': 'Company profile is required.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        with transaction.atomic():
            matching_entries = KBEntry.objects.filter(
                Q(question__icontains=search_term) | Q(answer__icontains=search_term)
            )
            results_count = matching_entries.count()

            QueryLog.objects.create(
                company=company,
                search_term=search_term,
                results_count=results_count,
            )

        results = KBEntrySerializer(matching_entries, many=True).data
        response_serializer = KBQueryResponseSerializer(
            {'search': search_term, 'count': results_count, 'results': results}
        )

        return Response(response_serializer.data)


class UsageSummaryView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        total_queries = QueryLog.objects.aggregate(total=Count('id'))
        active_companies = QueryLog.objects.values('company').distinct().count()
        top_search_terms = (
            QueryLog.objects.values('search_term')
            .annotate(count=Count('id'))
            .order_by('-count')[:5]
        )

        response_serializer = UsageSummarySerializer(
            {
                'total_queries': total_queries['total'] or 0,
                'active_companies': active_companies,
                'top_search_terms': list(top_search_terms),
            }
        )

        return Response(response_serializer.data, status=status.HTTP_200_OK)
