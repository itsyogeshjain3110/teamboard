from rest_framework import serializers

from .models import KBEntry


class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField(required=False)
    password = serializers.CharField(required=False, write_only=True)
    company_name = serializers.CharField(required=False)
    email = serializers.EmailField(required=False, allow_blank=True)

    def validate(self, attrs):
        if not attrs.get('username') or not attrs.get('password') or not attrs.get('company_name'):
            raise serializers.ValidationError('username, password, and company_name are required.')
        return attrs


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField(required=False)
    password = serializers.CharField(required=False, write_only=True)

    def validate(self, attrs):
        if not attrs.get('username') or not attrs.get('password'):
            raise serializers.ValidationError('username and password are required.')
        return attrs


class AuthResponseSerializer(serializers.Serializer):
    company_name = serializers.CharField()
    access = serializers.CharField()
    api_key = serializers.CharField()
    email = serializers.EmailField(required=False, allow_blank=True)
    username = serializers.CharField(required=False)

    def to_representation(self, instance):
        data = super().to_representation(instance)
        if not data.get('email'):
            data.pop('email', None)
        return data


class KBQueryRequestSerializer(serializers.Serializer):
    search = serializers.CharField(required=False)

    def validate(self, attrs):
        if not attrs.get('search'):
            raise serializers.ValidationError('search key is required.')
        return attrs


class KBEntrySerializer(serializers.ModelSerializer):
    class Meta:
        model = KBEntry
        fields = ['id', 'question', 'answer', 'category']


class KBQueryResponseSerializer(serializers.Serializer):
    search = serializers.CharField()
    count = serializers.IntegerField()
    results = KBEntrySerializer(many=True)


class TopSearchTermSerializer(serializers.Serializer):
    search_term = serializers.CharField()
    count = serializers.IntegerField()


class UsageSummarySerializer(serializers.Serializer):
    total_queries = serializers.IntegerField()
    active_companies = serializers.IntegerField()
    top_search_terms = TopSearchTermSerializer(many=True)