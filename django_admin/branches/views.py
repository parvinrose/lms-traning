from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Branch
from .forms import BranchForm


@login_required
def branch_list(request):
    branches = Branch.objects.all()
    return render(request, "branches/branch_list.html", {"branches": branches})


@login_required
def branch_create(request):
    if request.method == "POST":
        form = BranchForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Branch created successfully.")
            return redirect("branch_list")
    else:
        form = BranchForm()
    return render(request, "branches/branch_form.html", {"form": form, "title": "Add Branch"})


@login_required
def branch_update(request, pk):
    branch = get_object_or_404(Branch, pk=pk)
    if request.method == "POST":
        form = BranchForm(request.POST, instance=branch)
        if form.is_valid():
            form.save()
            messages.success(request, "Branch updated successfully.")
            return redirect("branch_list")
    else:
        form = BranchForm(instance=branch)
    return render(request, "branches/branch_form.html", {"form": form, "title": "Edit Branch"})


@login_required
def branch_delete(request, pk):
    branch = get_object_or_404(Branch, pk=pk)
    if request.method == "POST":
        branch.delete()
        messages.success(request, "Branch deleted successfully.")
        return redirect("branch_list")
    return render(request, "branches/branch_confirm_delete.html", {"branch": branch})
