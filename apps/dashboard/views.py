from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q, Sum
from django.shortcuts import render

from apps.transactions.models import Transaction


@login_required
def dashboard(request):
    user_transactions = Transaction.objects.filter(user=request.user)

    stats = user_transactions.aggregate(
        total_transactions=Count('id'),
        total_amount=Sum('amount', filter=Q(status='success')),
        total_fees=Sum('fee', filter=Q(status='success')),
        success_count=Count('id', filter=Q(status='success')),
        failed_count=Count('id', filter=Q(status='failed')),
        pending_count=Count('id', filter=Q(status='pending')),
    )

    context = {
        'transactions': user_transactions[:5],
        'total_transactions': stats['total_transactions'],
        'total_amount': stats['total_amount'] or 0,
        'total_fees': stats['total_fees'] or 0,
        'success_count': stats['success_count'],
        'failed_count': stats['failed_count'],
        'pending_count': stats['pending_count'],
        'user': request.user,
    }

    return render(request, 'dashboard/dashboard.html', context)
