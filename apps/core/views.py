from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic.base import TemplateView


class HomeView(TemplateView):

    def get_template_names(self):
        if self.request.user.is_authenticated:
            return ["core/home.html"]
        return ["core/landing.html"]