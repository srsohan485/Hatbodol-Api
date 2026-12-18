from django.conf import settings
from django.db import models


class Division(models.Model):
    code = models.PositiveIntegerField(unique=True)  # ডেটাসেটের নিজস্ব id
    name = models.CharField(max_length=100)
    bn_name = models.CharField(max_length=100)

    class Meta:
        ordering = ["bn_name"]

    def __str__(self):
        return self.bn_name


class District(models.Model):
    code = models.PositiveIntegerField(unique=True)
    division = models.ForeignKey(Division, on_delete=models.CASCADE, related_name="districts")
    name = models.CharField(max_length=100)
    bn_name = models.CharField(max_length=100)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)

    class Meta:
        ordering = ["bn_name"]

    def __str__(self):
        return self.bn_name


class Upazila(models.Model):
    code = models.PositiveIntegerField(unique=True)
    district = models.ForeignKey(District, on_delete=models.CASCADE, related_name="upazilas")
    name = models.CharField(max_length=100)
    bn_name = models.CharField(max_length=100)

    class Meta:
        ordering = ["bn_name"]

    def __str__(self):
        return self.bn_name


class Union(models.Model):
    code = models.PositiveIntegerField(unique=True)
    upazila = models.ForeignKey(Upazila, on_delete=models.CASCADE, related_name="unions")
    name = models.CharField(max_length=100)
    bn_name = models.CharField(max_length=100)

    class Meta:
        ordering = ["bn_name"]

    def __str__(self):
        return self.bn_name


class UserLocation(models.Model):
    """ব্যবহারকারীর বেছে নেওয়া এলাকা"""
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="location")
    division = models.ForeignKey(Division, on_delete=models.SET_NULL, null=True)
    district = models.ForeignKey(District, on_delete=models.SET_NULL, null=True)
    upazila = models.ForeignKey(Upazila, on_delete=models.SET_NULL, null=True)
    union = models.ForeignKey(Union, on_delete=models.SET_NULL, null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)
