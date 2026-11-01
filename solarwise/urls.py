# Main URL routing table for SolarWise
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Admin portal
    path('admin/', admin.site.urls),
    
    # Core calculator & home pages
    path('', include('calculator.urls')),
    
    # Solar vendors directory & quote requests
    path('vendors/', include('vendors.urls')),
    
    # User auth, login, signup aur user dashboard
    path('accounts/', include('accounts.urls')),
]

# Development mode me uploaded bills (media files) serve karne ke liye
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
