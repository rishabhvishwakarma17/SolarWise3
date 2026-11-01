from django.test import TestCase
from django.contrib.auth.models import User

class AccountModelTest(TestCase):
    def test_user_profile_creation(self):
        # User banne pe automatically profile create hone ka check
        user = User.objects.create_user(username="rohit", password="Password123!")
        self.assertTrue(hasattr(user, 'profile'))
