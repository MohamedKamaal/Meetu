from rest_framework import serializers


class GoogleCallbackSerializer(serializers.Serializer):

    state = serializers.CharField(max_length=200, required=True)
    code = serializers.CharField(max_length=200, required=True)
    error = serializers.CharField(max_length=200, required=False)

    def validate(self, attrs):
        error = attrs.get("error")
        if error:
            raise serializers.ValidationError(detail=error, code="invalid_callback")
        return attrs
