from django.test import TestCase
from django.contrib.auth.models import User
from django.utils import timezone

from usuarios.models import Membership, MembershipPlan, Profile


class ProfileSignalTests(TestCase):
    def test_profile_created_with_user(self):
        user = User.objects.create_user(username="nando", password="GymFit#2026")
        self.assertTrue(Profile.objects.filter(user=user).exists())


class MembershipTests(TestCase):
    def test_active_membership(self):
        user = User.objects.create_user(username="lia", password="GymFit#2026")
        Membership.objects.create(
            user=user,
            plan=MembershipPlan.MENSUAL,
            start_date=timezone.localdate(),
            end_date=timezone.localdate(),
            price=499,
        )
        self.assertTrue(user.profile.active_membership.is_active)
