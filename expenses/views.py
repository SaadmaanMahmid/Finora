from django.shortcuts import render

def dashboard(request):
    template_name = 'dashboard/index.html'
    return render(request, template_name)
