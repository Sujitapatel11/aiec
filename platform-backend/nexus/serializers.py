from rest_framework import serializers


def clean_text(value, minimum, maximum):
    if not isinstance(value, str) or any(ord(c) < 32 and c not in '\n\r\t' for c in value):
        raise serializers.ValidationError('Check this field.')
    value = value.strip()
    if not minimum <= len(value) <= maximum:
        raise serializers.ValidationError('Check this field.')
    return value


class StrictFieldsSerializer(serializers.Serializer):
    """Reject fields outside the allowlist rather than silently ignoring write requests."""
    def to_internal_value(self, data):
        if isinstance(data, dict):
            unknown = set(data).difference(self.fields)
            if unknown:
                raise serializers.ValidationError({key: ['Unknown field.'] for key in sorted(unknown)})
        return super().to_internal_value(data)


class RegisterSerializer(StrictFieldsSerializer):
    email = serializers.EmailField(max_length=254, allow_blank=False)
    password = serializers.CharField(max_length=1024, trim_whitespace=False)
    name = serializers.CharField(required=False, max_length=120, allow_blank=True)
    request_key = serializers.CharField(max_length=128, allow_blank=False)


class SignInSerializer(serializers.Serializer):
    email = serializers.CharField(max_length=254)
    password = serializers.CharField(max_length=1024, trim_whitespace=False)


class LocalResetSerializer(SignInSerializer):
    password = serializers.CharField(max_length=1024, trim_whitespace=False)


class EmailSerializer(serializers.Serializer):
    email = serializers.CharField(max_length=254)


class LocalResetLinkSerializer(EmailSerializer):
    password = serializers.CharField(max_length=1024, trim_whitespace=False)


class TokenSerializer(serializers.Serializer):
    token = serializers.CharField(max_length=256)


class PasswordTokenSerializer(TokenSerializer):
    new_password = serializers.CharField(max_length=1024, trim_whitespace=False)


class WorkspaceSerializer(StrictFieldsSerializer):
    name = serializers.CharField(max_length=120)
    slug = serializers.CharField(max_length=48)
    timezone = serializers.CharField(max_length=64)
    request_key = serializers.UUIDField()


class SiteSerializer(StrictFieldsSerializer):
    version = serializers.IntegerField(min_value=0, max_value=2147483647)
    brand_name = serializers.CharField(max_length=120)
    headline = serializers.CharField(max_length=160, allow_blank=True)
    summary = serializers.CharField(max_length=800, allow_blank=True)
