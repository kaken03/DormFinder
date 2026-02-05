from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from django.db.models import Q
from .models import CustomUser, Dorm, DormImage
from .forms import RegistrationForm, LoginForm, DormForm, DormImageForm, DormSearchForm, DormImageFormSet, UserProfileForm, ForgotPasswordForm
import cloudinary
import cloudinary.uploader

# ============= AUTHENTICATION VIEWS =============

def landing(request):
    """Landing page for unauthenticated users"""
    if request.user.is_authenticated:
        if request.user.role == 'owner':
            return redirect('owner_dashboard')
        else:
            return redirect('renter_home')
    return render(request, 'dorms/landing.html')


def register(request):
    """User registration view"""
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            if user.role == 'owner':
                return redirect('owner_dashboard')
            else:
                return redirect('renter_home')
    else:
        form = RegistrationForm()
    return render(request, 'dorms/register.html', {'form': form})


def user_login(request):
    """User login view"""
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            if user.role == 'owner':
                return redirect('owner_dashboard')
            else:
                return redirect('renter_home')
    else:
        form = LoginForm()
    return render(request, 'dorms/login.html', {'form': form})


def forgot_password(request):
    """Forgot password view"""
    if request.method == 'POST':
        form = ForgotPasswordForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            # TODO: Send password reset email
            return render(request, 'dorms/forgot_password_done.html', {'email': email})
    else:
        form = ForgotPasswordForm()
    return render(request, 'dorms/forgot_password.html', {'form': form})


@login_required(login_url='login')
def user_logout(request):
    """User logout view"""
    logout(request)
    return redirect('landing')


@login_required(login_url='login')
def user_profile(request):
    """User profile view - view and update user information"""
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect('user_profile')
    else:
        form = UserProfileForm(instance=request.user)
    
    return render(request, 'dorms/profile.html', {'form': form, 'user': request.user})


# ============= OWNER VIEWS =============

@login_required(login_url='login')
def owner_dashboard(request):
    """Owner dashboard showing their dorms"""
    if request.user.role != 'owner':
        return redirect('renter_home')
    
    dorms = request.user.dorms.all()
    return render(request, 'dorms/owner_dashboard.html', {'dorms': dorms})


@login_required(login_url='login')
@login_required(login_url='login')
def create_dorm(request):
    """Create a new dorm listing with images"""
    if request.user.role != 'owner':
        return redirect('renter_home')
    
    if request.method == 'POST':
        form = DormForm(request.POST)
        image_formset = DormImageFormSet(request.POST, request.FILES)
        
        if form.is_valid() and image_formset.is_valid():
            # Save the dorm
            dorm = form.save(commit=False)
            dorm.owner = request.user
            dorm.save()
            
            # Save images to Cloudinary
            for image_form in image_formset:
                if image_form.cleaned_data.get('image'):
                    image_file = image_form.cleaned_data.get('image')
                    try:
                        # Upload to Cloudinary
                        result = cloudinary.uploader.upload(
                            image_file,
                            folder='dorm_images',
                            resource_type='auto'
                        )
                        # Save the Cloudinary URL to the model
                        dorm_image = DormImage.objects.create(
                            dorm=dorm,
                            image=result['secure_url']
                        )
                    except Exception as e:
                        print(f"Cloudinary upload error: {e}")
                        continue
            
            return redirect('owner_dashboard')
    else:
        form = DormForm()
        image_formset = DormImageFormSet()
    
    return render(request, 'dorms/create_dorm.html', {
        'form': form, 
        'image_formset': image_formset
    })


@login_required(login_url='login')
def edit_dorm(request, pk):
    """Edit dorm listing with inline image upload"""
    dorm = get_object_or_404(Dorm, pk=pk)
    
    if dorm.owner != request.user:
        return redirect('owner_dashboard')
    
    if request.method == 'POST':
        form = DormForm(request.POST, instance=dorm)
        
        # Handle image upload
        new_image = request.FILES.get('new_image')
        if new_image and dorm.images.count() < 3:
            try:
                # Upload to Cloudinary
                result = cloudinary.uploader.upload(
                    new_image,
                    folder='dorm_images',
                    resource_type='auto'
                )
                # Save the Cloudinary URL to the model
                DormImage.objects.create(dorm=dorm, image=result['secure_url'])
            except Exception as e:
                print(f"Cloudinary upload error: {e}")
        
        if form.is_valid():
            form.save()
            return redirect('owner_dashboard')
    else:
        form = DormForm(instance=dorm)
    
    images = dorm.images.all()
    return render(request, 'dorms/edit_dorm.html', {'form': form, 'dorm': dorm, 'images': images})


@login_required(login_url='login')
def delete_dorm(request, pk):
    """Delete dorm listing"""
    dorm = get_object_or_404(Dorm, pk=pk)
    
    if dorm.owner != request.user:
        return redirect('owner_dashboard')
    
    if request.method == 'POST':
        dorm.delete()
        return redirect('owner_dashboard')
    
    return render(request, 'dorms/delete_dorm.html', {'dorm': dorm})


@login_required(login_url='login')
def upload_dorm_image(request, pk):
    """Upload image to dorm listing (max 3 images per dorm)"""
    dorm = get_object_or_404(Dorm, pk=pk)
    
    if dorm.owner != request.user:
        return redirect('owner_dashboard')
    
    # Check if dorm already has 3 images
    image_count = dorm.images.count()
    if image_count >= 3:
        return render(request, 'dorms/upload_image.html', {
            'form': None,
            'dorm': dorm,
            'error': 'This dorm already has the maximum of 3 images. Please delete an image to upload a new one.'
        })
    
    if request.method == 'POST':
        form = DormImageForm(request.POST, request.FILES)
        if form.is_valid():
            image_file = form.cleaned_data.get('image')
            try:
                # Upload to Cloudinary
                result = cloudinary.uploader.upload(
                    image_file,
                    folder='dorm_images',
                    resource_type='auto'
                )
                # Save the Cloudinary URL to the model
                DormImage.objects.create(dorm=dorm, image=result['secure_url'])
                return redirect('edit_dorm', pk=pk)
            except Exception as e:
                print(f"Cloudinary upload error: {e}")
    else:
        form = DormImageForm()
    
    return render(request, 'dorms/upload_image.html', {
        'form': form,
        'dorm': dorm,
        'images_count': image_count,
        'max_images': 3
    })


@login_required(login_url='login')
def delete_dorm_image(request, pk):
    """Delete dorm image"""
    image = get_object_or_404(DormImage, pk=pk)
    dorm_id = image.dorm.id
    
    if image.dorm.owner != request.user:
        return redirect('owner_dashboard')
    
    if request.method == 'POST':
        image.delete()
        return redirect('edit_dorm', pk=dorm_id)
    
    return render(request, 'dorms/delete_image.html', {'image': image})


# ============= RENTER VIEWS =============

def renter_home(request):
    """Renter home page with dorm listings"""
    dorms = Dorm.objects.all().order_by('-created_at')
    form = DormSearchForm(request.GET or None)
    
    if form.is_valid():
        location = form.cleaned_data.get('location')
        min_price = form.cleaned_data.get('min_price')
        max_price = form.cleaned_data.get('max_price')
        availability = form.cleaned_data.get('availability')
        
        if location:
            dorms = dorms.filter(location__icontains=location)
        if min_price is not None:
            dorms = dorms.filter(price__gte=min_price)
        if max_price is not None:
            dorms = dorms.filter(price__lte=max_price)
        if availability:
            dorms = dorms.filter(availability=availability)
    
    return render(request, 'dorms/renter_home.html', {'dorms': dorms, 'form': form})


def dorm_detail(request, pk):
    """Dorm detail page"""
    dorm = get_object_or_404(Dorm, pk=pk)
    images = dorm.images.all()
    return render(request, 'dorms/dorm_detail.html', {'dorm': dorm, 'images': images})


# ============= OPTIONAL: SEARCH VIEW =============

def search_dorms(request):
    """Search dorms by location, price, and availability"""
    dorms = Dorm.objects.all()
    form = DormSearchForm(request.GET or None)
    
    if form.is_valid():
        location = form.cleaned_data.get('location')
        min_price = form.cleaned_data.get('min_price')
        max_price = form.cleaned_data.get('max_price')
        availability = form.cleaned_data.get('availability')
        
        if location:
            dorms = dorms.filter(location__icontains=location)
        if min_price is not None:
            dorms = dorms.filter(price__gte=min_price)
        if max_price is not None:
            dorms = dorms.filter(price__lte=max_price)
        if availability:
            dorms = dorms.filter(availability=availability)
    
    return render(request, 'dorms/search_results.html', {'dorms': dorms, 'form': form})
