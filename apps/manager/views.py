from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Sum, Count, Q
from django.utils import timezone
from datetime import timedelta
from django.contrib.admin.views.decorators import staff_member_required
from django.views.decorators.http import require_POST

from apps.accounts.decorators import admin_required
from apps.orders.models import Order, OrderItem
from apps.catalog.models import Product, Category, Brand
from apps.accounts.models import CustomUser


# ─────────────────────────────────────────
#  Dashboard
# ─────────────────────────────────────────

@admin_required
def dashboard(request):
    import json
    from django.db.models import Sum, Count, Q
    from django.db.models.functions import TruncDay, TruncMonth

    now = timezone.now()
    ninety_days_ago = now - timedelta(days=90)
    thirty_days_ago  = now - timedelta(days=30)
    seven_days_ago   = now - timedelta(days=7)

    # ── Core Stats ──
    total_orders     = Order.objects.count()
    pending_orders   = Order.objects.filter(order_status='pending').count()
    processing_orders = Order.objects.filter(order_status__in=['confirmed','processing','shipped']).count()
    delivered_orders = Order.objects.filter(order_status='delivered').count()
    cancelled_orders = Order.objects.filter(order_status='cancelled').count()

    total_revenue = Order.objects.filter(
        order_status='delivered'
    ).aggregate(total=Sum('total_amount'))['total'] or 0

    monthly_revenue = Order.objects.filter(
        order_status='delivered',
        created_at__gte=thirty_days_ago
    ).aggregate(total=Sum('total_amount'))['total'] or 0

    total_customers = CustomUser.objects.filter(user_type='customer').count()
    new_customers   = CustomUser.objects.filter(
        user_type='customer', date_joined__gte=thirty_days_ago
    ).count()
    total_products  = Product.objects.filter(product_status='active').count()

    # ── Build 90-day chart data (pure Python, no pandas timezone issues) ──
    from django.db.models.functions import TruncDay
    from django.utils import timezone as tz_mod
    local_now = now.astimezone(tz_mod.get_current_timezone())

    def _day_key(dt):
        """Convert any datetime (tz-aware or naive) to local date."""
        if hasattr(dt, 'astimezone'):
            dt = dt.astimezone(tz_mod.get_current_timezone())
        return dt.date() if hasattr(dt, 'date') else dt

    # Revenue per day (delivered orders only)
    rev_by_day = {}
    for row in (Order.objects
                .filter(order_status='delivered', created_at__gte=ninety_days_ago)
                .annotate(day=TruncDay('created_at'))
                .values('day')
                .annotate(revenue=Sum('total_amount'))
                .order_by('day')):
        rev_by_day[_day_key(row['day'])] = float(row['revenue'] or 0)

    # Order count per day (all statuses)
    ord_by_day = {}
    for row in (Order.objects
                .filter(created_at__gte=ninety_days_ago)
                .annotate(day=TruncDay('created_at'))
                .values('day')
                .annotate(count=Count('id'))
                .order_by('day')):
        ord_by_day[_day_key(row['day'])] = int(row['count'] or 0)

    # Per-status order counts per day
    per_status_data = {}
    for st in ['pending', 'confirmed', 'processing', 'shipped', 'delivered', 'cancelled']:
        st_by_day = {}
        for row in (Order.objects
                    .filter(order_status=st, created_at__gte=ninety_days_ago)
                    .annotate(day=TruncDay('created_at'))
                    .values('day')
                    .annotate(count=Count('id'))
                    .order_by('day')):
            st_by_day[_day_key(row['day'])] = int(row['count'] or 0)
        per_status_data[st] = []
        for i in range(90):
            d = (local_now - timedelta(days=89 - i)).date()
            per_status_data[st].append(st_by_day.get(d, 0))

    # Build label/revenue/orders arrays for last 90 days
    chart_labels  = []
    chart_revenue = []
    chart_orders  = []
    for i in range(90):
        d = (local_now - timedelta(days=89 - i)).date()
        chart_labels.append(d.strftime('%d %b'))
        chart_revenue.append(rev_by_day.get(d, 0))
        chart_orders.append(ord_by_day.get(d, 0))




    # ── Weekly order count trend (last 8 weeks) via pandas ──
    weekly_qs = (
        Order.objects
        .filter(created_at__gte=now - timedelta(weeks=8))
        .annotate(month=TruncMonth('created_at'))
        .values('month')
        .annotate(cnt=Count('id'))
        .order_by('month')
    )
    weekly_data = {str(r['month'].date()): r['cnt'] for r in weekly_qs} if weekly_qs else {}

    # ── Order Status Breakdown (for donut chart) ──
    status_data = {
        'Kutayotgan':    pending_orders,
        'Jarayonda':     processing_orders,
        'Yetkazildi':    delivered_orders,
        'Bekor qilindi': cancelled_orders,
    }

    # ── Top Products by revenue ──
    top_products_qs = list(
        OrderItem.objects
        .values('product__product_name')
        .annotate(total=Sum('subtotal'), qty=Sum('quantity'))
        .order_by('-total')[:6]
    )
    top_product_names = [r['product__product_name'] or "Noma'lum" for r in top_products_qs]
    top_product_sales = [float(r['total'] or 0) for r in top_products_qs]

    # ── Revenue change % (vs previous 30 days) ──
    prev_revenue = Order.objects.filter(
        order_status='delivered',
        created_at__gte=thirty_days_ago - timedelta(days=30),
        created_at__lt=thirty_days_ago
    ).aggregate(total=Sum('total_amount'))['total'] or 0

    if prev_revenue > 0:
        revenue_change = round(((monthly_revenue - prev_revenue) / prev_revenue) * 100, 1)
    else:
        revenue_change = 100.0 if monthly_revenue > 0 else 0.0

    # ── NEW: Super Admin BI (Business Intelligence) ──
    from apps.accounts.models import SellerWallet, Expense

    # 1. Financial Health
    total_expenses = Expense.objects.aggregate(total=Sum('amount'))['total'] or 0
    seller_debt = SellerWallet.objects.aggregate(total=Sum('balance'))['total'] or 0
    
    # Absolute Net Profit = Total Revenue - Total Cost of Goods - Total Expenses
    # (Note: total_revenue here is already delivered only)
    from django.db.models import F, FloatField, ExpressionWrapper
    
    cost_agg = OrderItem.objects.filter(
        order__order_status='delivered',
        product__cost_price__isnull=False
    ).aggregate(
        total_cost=Sum(
            ExpressionWrapper(F('product__cost_price') * F('quantity'), output_field=FloatField())
        )
    )
    total_cost_goods = cost_agg['total_cost'] or 0
    absolute_net_profit = float(total_revenue) - total_cost_goods - float(total_expenses)

    # 2. Stale Products (30+ days no sales)
    stale_date = now - timedelta(days=30)
    stale_products = Product.objects.filter(
        Q(last_sold_at__lt=stale_date) | Q(last_sold_at__isnull=True, created_at__lt=stale_date),
        product_status='active'
    ).order_by('last_sold_at')[:10]

    # 3. VIP Customers
    top_customers = CustomUser.objects.filter(user_type='customer').order_by('-lifetime_value')[:10]

    # 4. Active Flash Sales
    active_flash_sales = Product.objects.filter(
        discount_ends_at__gt=now,
        sale_price__isnull=False
    ).count()

    recent_orders = Order.objects.select_related('user').order_by('-created_at')[:8]

    context = {
        'today':             now,
        'total_orders':      total_orders,
        'pending_orders':    pending_orders,
        'processing_orders': processing_orders,
        'delivered_orders':  delivered_orders,
        'cancelled_orders':  cancelled_orders,
        'total_revenue':     total_revenue,
        'monthly_revenue':   monthly_revenue,
        'revenue_change':    revenue_change,
        'total_customers':   total_customers,
        'new_customers':     new_customers,
        'total_products':    total_products,
        'recent_orders':     recent_orders,
        
        # BI Stats
        'total_expenses':      total_expenses,
        'seller_debt':         seller_debt,
        'absolute_net_profit': absolute_net_profit,
        'stale_products':      stale_products,
        'top_customers':       top_customers,
        'active_flash_sales':  active_flash_sales,

        # Chart data (JSON)
        'chart_labels':       json.dumps(chart_labels),
        'chart_revenue':      json.dumps(chart_revenue),
        'chart_orders':       json.dumps(chart_orders),
        'status_data_labels': json.dumps(list(status_data.keys())),
        'status_data_values': json.dumps(list(status_data.values())),
        'top_product_names':  json.dumps(top_product_names),
        'top_product_sales':  json.dumps(top_product_sales),
        'per_status_data':    json.dumps(per_status_data),
    }
    return render(request, 'manager/dashboard.html', context)


# ─────────────────────────────────────────
#  Analytics
# ─────────────────────────────────────────

@admin_required
def analytics(request):
    import json
    from decimal import Decimal
    from django.db.models import Avg, Sum, F, ExpressionWrapper, DecimalField
    from apps.catalog.models import Product
    from apps.warehouse.models import Inventory

    now = timezone.now()
    thirty_days_ago = now - timedelta(days=30)
    ninety_days_ago = now - timedelta(days=90)

    # ── 1. PRODUCT MARGIN ANALYSIS ──
    # Fetch products with cost_price and base_price/sale_price
    from django.db.models import FloatField, IntegerField
    from django.db.models.functions import Coalesce

    products_with_cost = (
        Product.objects
        .select_related('seller', 'category', 'brand')
        .prefetch_related('inventory')
        .filter(cost_price__isnull=False)
        .annotate(
            agg_rev=Coalesce(Sum('order_items__subtotal'), 0.0, output_field=FloatField()),
            agg_qty=Coalesce(Sum('order_items__quantity'), 0, output_field=IntegerField())
        )
        .order_by('-created_at')
    )

    margin_data = []
    for p in products_with_cost:
        sell = float(p.current_price)
        cost = float(p.cost_price)
        margin_amount = sell - cost
        margin_pct = round((margin_amount / sell) * 100, 1) if sell > 0 else 0
        stock = p.total_stock

        # Revenue from actual sales (calculated directly via DB annotation)
        total_rev = p.agg_rev
        total_qty = p.agg_qty
        total_cost_sold = cost * total_qty
        total_profit = total_rev - total_cost_sold

        margin_data.append({
            'id': p.id,
            'name': p.product_name,
            'category': p.category.category_name if p.category else '—',
            'seller': f"{p.seller.first_name} {p.seller.last_name}".strip() or p.seller.username,
            'cost_price': cost,
            'sell_price': sell,
            'base_price': float(p.base_price),
            'sale_price': float(p.sale_price) if p.sale_price else None,
            'margin_amount': round(margin_amount, 2),
            'margin_pct': margin_pct,
            'stock': stock,
            'total_sold_qty': total_qty,
            'total_revenue': round(total_rev, 2),
            'total_profit': round(total_profit, 2),
            'status': p.product_status,
        })

    # Sort by margin_pct descending
    margin_data.sort(key=lambda x: x['margin_pct'], reverse=True)

    # ── 2. SELLER PERFORMANCE ──
    from apps.accounts.models import CustomUser
    sellers = CustomUser.objects.filter(user_type__in=['seller', 'admin']).order_by('first_name')

    seller_stats = []
    for seller in sellers:
        prods = Product.objects.filter(seller=seller)
        prod_ids = list(prods.values_list('id', flat=True))

        items_qs = OrderItem.objects.filter(product_id__in=prod_ids)
        revenue = items_qs.aggregate(rev=Sum('subtotal'), qty=Sum('quantity'))
        total_rev = float(revenue['rev'] or 0)
        total_qty = int(revenue['qty'] or 0)

        # Profit estimate (if cost_price available)
        profit = 0
        for item in items_qs.select_related('product'):
            if item.product and item.product.cost_price:
                profit += float(item.subtotal) - float(item.product.cost_price) * item.quantity

        seller_stats.append({
            'id': seller.id,
            'name': f"{seller.first_name} {seller.last_name}".strip() or seller.username,
            'username': seller.username,
            'product_count': prods.count(),
            'total_sold_qty': total_qty,
            'total_orders': items_qs.values('order').distinct().count(),
            'total_revenue': round(total_rev, 2),
            'total_profit': round(profit, 2),
            'profit_margin': round((profit / total_rev * 100), 1) if total_rev > 0 else 0,
        })
    seller_stats.sort(key=lambda x: x['total_revenue'], reverse=True)

    # ── 3. CANCELLED ORDERS ANALYSIS ──
    cancelled_orders_qs = (
        Order.objects
        .filter(order_status='cancelled')
        .select_related('user')
        .prefetch_related('items__product__seller')
        .order_by('-cancelled_at', '-created_at')
    )

    # Group cancellation reasons
    reason_counts = {}
    for o in cancelled_orders_qs:
        reason = o.cancellation_reason.strip() if o.cancellation_reason else 'Sabab ko\'rsatilmagan'
        # Extract first part (before colon) as the category
        key = reason.split(':')[0].strip()
        reason_counts[key] = reason_counts.get(key, 0) + 1

    cancelled_count = cancelled_orders_qs.count()
    total_cancelled_value = cancelled_orders_qs.aggregate(v=Sum('total_amount'))['v'] or 0

    # Recent 30 days cancelled
    recent_cancelled = cancelled_orders_qs.filter(
        created_at__gte=thirty_days_ago
    ).count()

    # ── 4. TOP PRODUCTS ──
    top_products = list(
        OrderItem.objects
        .values('product__id', 'product__product_name', 'product__cost_price',
                'product__base_price', 'product__sale_price', 'product__product_status')
        .annotate(
            total_revenue=Sum('subtotal'),
            total_qty=Sum('quantity')
        )
        .order_by('-total_revenue')[:15]
    )

    top_products_enriched = []
    for tp in top_products:
        sell = float(tp['product__sale_price'] or tp['product__base_price'] or 0)
        cost = float(tp['product__cost_price'] or 0)
        qty = int(tp['total_qty'] or 0)
        rev = float(tp['total_revenue'] or 0)
        profit = rev - (cost * qty) if cost > 0 else None

        top_products_enriched.append({
            'id': tp['product__id'],
            'name': tp['product__product_name'],
            'total_revenue': round(rev, 2),
            'total_qty': qty,
            'sell_price': sell,
            'cost_price': cost if cost > 0 else None,
            'profit': round(profit, 2) if profit is not None else None,
            'margin_pct': round((profit / rev * 100), 1) if (profit is not None and rev > 0) else None,
            'status': tp['product__product_status'],
        })

    # ── 5. ADVANCED FINANCIALS & OVERALL STATS ──
    from django.db.models import Sum, F, DecimalField, ExpressionWrapper
    from django.db.models.functions import Coalesce
    from apps.warehouse.models import InventoryMovement
    from apps.accounts.models import Expense
    from apps.returns.models import Return

    # 5.1. Pul tikildi (Total Invested Capital)
    inv_agg = Inventory.objects.filter(quantity_available__gt=0).aggregate(
        invested=Sum(F('quantity_available') * Coalesce('product__cost_price', 0.0, output_field=DecimalField()), output_field=DecimalField()),
        # Kutilayotgan daromad (Expected Revenue based on current prices)
        expected=Sum(F('quantity_available') * ExpressionWrapper(
            Coalesce('product__sale_price', 'product__base_price', 0.0, output_field=DecimalField()), output_field=DecimalField()
        ), output_field=DecimalField())
    )
    total_invested = float(inv_agg['invested'] or 0)
    expected_revenue = float(inv_agg['expected'] or 0)
    expected_markup = expected_revenue - total_invested if expected_revenue > total_invested else 0

    # 5.2. Qanchaga sotildi (Total Revenue)
    total_revenue_all = float(Order.objects.filter(order_status='delivered').aggregate(t=Sum('total_amount'))['t'] or 0)
    monthly_revenue = float(Order.objects.filter(order_status='delivered', created_at__gte=thirty_days_ago).aggregate(t=Sum('total_amount'))['t'] or 0)

    # 5.3. Qancha foyda ko'rildi (Yalpi Foyda / Gross Profit)
    cogs_agg = OrderItem.objects.filter(order__order_status='delivered', product__cost_price__isnull=False).aggregate(
        cogs=Sum(F('quantity') * F('product__cost_price'), output_field=DecimalField())
    )
    total_cogs = float(cogs_agg['cogs'] or 0)
    total_gross_profit = total_revenue_all - total_cogs

    # 5.4. Xarajatlar (Expenses)
    expenses_agg = Expense.objects.aggregate(total=Sum('amount'))
    total_expenses = float(expenses_agg['total'] or 0)

    # 5.5. Zararlar (Losses)
    # Ombordagi zararlar
    warehouse_damages_agg = InventoryMovement.objects.filter(movement_type='damage', inventory__product__cost_price__isnull=False).aggregate(
        loss=Sum(F('quantity') * F('inventory__product__cost_price'), output_field=DecimalField())
    )
    warehouse_loss = float(warehouse_damages_agg['loss'] or 0)

    # Bekor qilingan / Qaytarilgan buyurtmalar zarari (using actual returns table)
    returns_agg = Return.objects.filter(return_status__in=['received', 'refunded']).aggregate(
        total_refund=Sum('refund_amount')
    )
    returns_loss = float(returns_agg['total_refund'] or 0)
    
    total_losses = warehouse_loss + returns_loss

    # 5.6. Foydadan qancha qoldi (Sof Foyda / Net Profit)
    net_profit = total_gross_profit - total_expenses - total_losses

    total_orders = Order.objects.count()
    delivered_count = Order.objects.filter(order_status='delivered').count()
    cancellation_rate = round((cancelled_count / total_orders * 100), 1) if total_orders > 0 else 0

    # ── DETAILED LISTS FOR FINANCE TAB ──
    expense_list = Expense.objects.select_related('created_by').order_by('-expense_date', '-id')[:50]
    damage_list = InventoryMovement.objects.filter(movement_type='damage').select_related('inventory__product', 'created_by').order_by('-created_at')[:50]
    return_list = Return.objects.filter(return_status__in=['received', 'refunded']).select_related('order', 'user').order_by('-created_at')[:50]

    context = {
        'margin_data': margin_data,
        'seller_stats': seller_stats,
        'cancelled_orders': cancelled_orders_qs[:50],
        'cancelled_count': cancelled_count,
        'total_cancelled_value': float(total_cancelled_value),
        
        # Advanced Financial Metrics
        'total_invested': round(total_invested, 2),
        'expected_revenue': round(expected_revenue, 2),
        'expected_markup': round(expected_markup, 2),
        'total_revenue_all': float(total_revenue_all),
        'monthly_revenue': float(monthly_revenue),
        'total_cogs': round(total_cogs, 2),
        'total_gross_profit': round(total_gross_profit, 2),
        'total_expenses': round(total_expenses, 2),
        'warehouse_loss': round(warehouse_loss, 2),
        'returns_loss': round(returns_loss, 2),
        'total_losses': round(total_losses, 2),
        'net_profit': round(net_profit, 2),
        'gross_margin_pct': round((total_gross_profit / float(total_revenue_all) * 100), 1) if total_revenue_all > 0 else 0,
        'net_margin_pct': round((net_profit / float(total_revenue_all) * 100), 1) if total_revenue_all > 0 else 0,

        'recent_cancelled': recent_cancelled,
        'reason_counts': reason_counts,
        'reason_counts_json': json.dumps(reason_counts),
        'top_products': top_products_enriched,
        'total_orders': total_orders,
        'delivered_count': delivered_count,
        'cancellation_rate': cancellation_rate,
        'expense_list': expense_list,
        'damage_list': damage_list,
        'return_list': return_list,
        'now': now,
    }
    return render(request, 'manager/analytics.html', context)


@staff_member_required
@require_POST
def add_expense(request):
    from apps.accounts.models import Expense
    title = request.POST.get('title')
    category = request.POST.get('category')
    amount = request.POST.get('amount')
    expense_date = request.POST.get('expense_date')

    if title and category and amount:
        try:
            Expense.objects.create(
                title=title,
                category=category,
                amount=amount,
                expense_date=expense_date or timezone.now().date(),
                created_by=request.user
            )
            messages.success(request, "Xarajat muvaffaqiyatli qo'shildi.")
        except Exception as e:
            messages.error(request, f"Xatolik: {e}")
    else:
        messages.error(request, "Barcha kerakli maydonlarni to'ldiring.")
        
    return redirect(f"{reverse('manager_analytics')}#panel-finance")



# ─────────────────────────────────────────
#  Orders
# ─────────────────────────────────────────

@admin_required
def order_list(request):
    status_filter = request.GET.get('status', '')
    query = request.GET.get('q', '').strip()
    orders = Order.objects.filter(order_type='retail').select_related('user').order_by('-created_at')

    if status_filter:
        orders = orders.filter(order_status=status_filter)
        
    if query:
        orders = orders.filter(
            Q(order_number__icontains=query) |
            Q(user__first_name__icontains=query) |
            Q(user__last_name__icontains=query) |
            Q(user__phone__icontains=query) |
            Q(delivery_phone__icontains=query) |
            Q(delivery_full_name__icontains=query)
        ).distinct()

    retail_orders = Order.objects.filter(order_type='retail')
    status_counts = {
        'all': retail_orders.count(),
        'pending': retail_orders.filter(order_status='pending').count(),
        'confirmed': retail_orders.filter(order_status='confirmed').count(),
        'processing': retail_orders.filter(order_status='processing').count(),
        'shipped': retail_orders.filter(order_status='shipped').count(),
        'delivered': retail_orders.filter(order_status='delivered').count(),
        'cancelled': retail_orders.filter(order_status='cancelled').count(),
    }

    context = {
        'orders': orders,
        'status_filter': status_filter,
        'status_counts': status_counts,
        'search_query': query,
    }

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        from django.template.loader import render_to_string
        from django.http import JsonResponse
        html = render_to_string('manager/order_list_partial.html', context, request=request)
        return JsonResponse({'html': html, 'status_filter': status_filter})

    return render(request, 'manager/order_list.html', context)


@admin_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    order_statuses = [
        ('pending',    'Kutayotgan'),
        ('confirmed',  'Tasdiqlangan'),
        ('processing', 'Tayyorlanmoqda'),
        ('shipped',    'Yo\'lga chiqdi'),
        ('delivered',  'Yetkazildi'),
        ('cancelled',  'Bekor qilingan'),
        ('refunded',   'Qaytarildi'),
    ]
    remaining_amount = max(order.total_amount - order.paid_amount, 0)
    pct = int((order.paid_amount / order.total_amount * 100)) if order.total_amount > 0 else 0
    transactions = order.transactions.filter(status='completed').order_by('-created_at')

    return render(request, 'manager/order_detail.html', {
        'order': order,
        'order_statuses': order_statuses,
        'remaining_amount': remaining_amount,
        'payment_percentage': pct,
        'transactions': transactions,
    })


@admin_required
def order_update_status(request, order_id):
    if request.method != 'POST':
        return redirect('manager_order_detail', order_id=order_id)

    from django.http import JsonResponse

    order = get_object_or_404(Order, id=order_id)
    new_status = request.POST.get('status')

    STATUS_LABELS = {
        'pending':    'Kutayotgan',
        'confirmed':  'Tasdiqlangan',
        'processing': 'Tayyorlanmoqda',
        'shipped':    "Yo'lga chiqdi",
        'delivered':  'Yetkazildi',
        'cancelled':  'Bekor qilingan',
        'refunded':   'Qaytarildi',
    }

    valid_statuses = list(STATUS_LABELS.keys())
    is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'

    if new_status in valid_statuses:
        old_status = order.order_status
        order.order_status = new_status

        # Auto-update timestamps — always set to current time
        now = timezone.now()
        if new_status == 'confirmed':   order.confirmed_at  = now
        if new_status == 'processing':  order.processing_at = now
        if new_status == 'shipped':     order.shipped_at    = now
        if new_status == 'delivered':   order.delivered_at  = now
        if new_status == 'cancelled':   order.cancelled_at  = now
        if new_status == 'refunded':    order.cancelled_at  = now

        # Auto-update payment status when delivered
        if new_status == 'delivered' and order.payment_method == 'cash':
            order.payment_status = 'paid'

        order.save()

        if is_ajax:
            from django.template.loader import render_to_string
            order_statuses = [
                ('pending',    'Kutayotgan'),
                ('confirmed',  'Tasdiqlangan'),
                ('processing', 'Tayyorlanmoqda'),
                ('shipped',    "Yo'lga chiqdi"),
                ('delivered',  'Yetkazildi'),
                ('cancelled',  'Bekor qilingan'),
                ('refunded',   'Qaytarildi'),
            ]
            stepper_html = render_to_string('manager/order_stepper_partial.html', {'order': order, 'order_statuses': order_statuses}, request=request)
            return JsonResponse({
                'success': True,
                'new_status': new_status,
                'new_status_label': STATUS_LABELS[new_status],
                'old_status': old_status,
                'stepper_html': stepper_html,
            })

        messages.success(request, f"Buyurtma #{order.order_number}: {STATUS_LABELS.get(old_status, old_status)} → {STATUS_LABELS[new_status]}")
    else:
        if is_ajax:
            return JsonResponse({'success': False, 'error': "Noto'g'ri status."})
        messages.error(request, "Noto'g'ri status.")

    return redirect('manager_order_detail', order_id=order_id)


@admin_required
def order_update_payment_status(request, order_id):
    if request.method != 'POST':
        return redirect('manager_order_detail', order_id=order_id)

    from django.http import JsonResponse
    from decimal import Decimal, InvalidOperation
    from apps.orders.models import PaymentTransaction
    order = get_object_or_404(Order, id=order_id)
    is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'

    paid_amount_str = request.POST.get('paid_amount')
    note = request.POST.get('note', '')

    if paid_amount_str is not None:
        try:
            amount = Decimal(paid_amount_str.replace(' ', '').replace(',', '.'))
            if amount <= 0:
                if is_ajax:
                    return JsonResponse({'success': False, 'error': "Summa 0 dan katta bo'lishi kerak."})
                return redirect('manager_order_detail', order_id=order_id)

            # Create a payment transaction
            PaymentTransaction.objects.create(
                order=order,
                amount=amount,
                payment_method=order.payment_method or 'cash',
                status='completed',
                transaction_reference=note or f"Manager to'lov #{order.transactions.count() + 1}",
            )

            # Recalculate from all transactions
            order.recalculate_paid()

        except (InvalidOperation, ValueError):
            if is_ajax:
                return JsonResponse({'success': False, 'error': "Noto'g'ri summa."})

    if is_ajax:
        remaining = max(order.total_amount - order.paid_amount, Decimal('0'))
        pct = int((order.paid_amount / order.total_amount * 100)) if order.total_amount > 0 else 0

        # Build transaction history
        txns = order.transactions.filter(status='completed').order_by('-created_at')
        history = []
        for t in txns:
            history.append({
                'id': t.id,
                'amount': str(t.amount),
                'note': t.transaction_reference,
                'date': t.created_at.strftime('%d.%m.%Y %H:%M'),
            })

        return JsonResponse({
            'success': True,
            'new_payment_status': order.payment_status,
            'new_payment_status_label': order.get_payment_status_display(),
            'paid_amount': str(order.paid_amount),
            'remaining': str(remaining),
            'percentage': pct,
            'history': history,
        })
    return redirect('manager_order_detail', order_id=order_id)


@admin_required
def order_update_address(request, order_id):
    if request.method != 'POST':
        return redirect('manager_order_detail', order_id=order_id)

    from django.http import JsonResponse
    order = get_object_or_404(Order, id=order_id)
    is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'

    # Update fields
    order.delivery_full_name = request.POST.get('full_name', order.delivery_full_name)
    order.delivery_phone = request.POST.get('phone', order.delivery_phone)
    order.delivery_street = request.POST.get('street', order.delivery_street)
    order.delivery_city = request.POST.get('city', order.delivery_city)
    order.delivery_region = request.POST.get('region', order.delivery_region)
    order.delivery_notes = request.POST.get('notes', order.delivery_notes)

    order.save()

    if is_ajax:
        return JsonResponse({
            'success': True,
            'full_name': order.delivery_full_name,
            'phone': order.delivery_phone,
            'street': order.delivery_street,
            'city': order.delivery_city,
            'region': order.delivery_region,
            'notes': order.delivery_notes,
        })

    messages.success(request, "Manzil ma'lumotlari yangilandi.")
    return redirect('manager_order_detail', order_id=order_id)


# ─────────────────────────────────────────
#  Products
# ─────────────────────────────────────────

import csv
from django.http import HttpResponse

# Generate VIP Export CSV
@admin_required
def export_vip_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="vip_customers.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['Ism-Familiya', 'Telefon/Email', 'Daraja', 'Umumiy Xarid (LTV)', 'Qoshilgan Sana'])
    
    vip_customers = CustomUser.objects.filter(user_type='customer').order_by('-lifetime_value')
    
    for user in vip_customers:
        contact = user.phone if user.phone else user.email
        writer.writerow([
            f"{user.first_name} {user.last_name}".strip() or "Noma'lum",
            contact,
            user.vip_tier.upper() if user.vip_tier else 'STANDARD',
            f"${user.lifetime_value}",
            user.date_joined.strftime("%Y-%m-%d")
        ])
        
    return response

@admin_required
def product_list(request):
    query = request.GET.get('q', '')
    category_filter = request.GET.get('category', '')
    is_stale = request.GET.get('stale') == 'true'

    products = Product.objects.select_related('brand', 'category').order_by('-product_status', '-created_at')

    if query:
        products = products.filter(product_name__icontains=query)
    if category_filter:
        products = products.filter(category__slug=category_filter)
    if is_stale:
        stale_date = timezone.now() - timedelta(days=30)
        products = products.filter(
            Q(last_sold_at__lt=stale_date) | Q(last_sold_at__isnull=True, created_at__lt=stale_date),
            product_status='active'
        )

    categories = Category.objects.all()

    context = {
        'products': products,
        'categories': categories,
        'query': query,
        'category_filter': category_filter,
        'total_products': products.count(),
    }
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        from django.template.loader import render_to_string
        from django.http import JsonResponse
        html = render_to_string('manager/product_list_partial.html', context, request=request)
        return JsonResponse({'html': html, 'total_products': context['total_products']})
        
    return render(request, 'manager/product_list.html', context)


@admin_required
def product_toggle_active(request, product_id):
    from django.http import JsonResponse
    product = get_object_or_404(Product, id=product_id)
    if product.product_status == 'active':
        product.product_status = 'discontinued'
        new_label = 'Nofaol'
        btn_label = 'Faollashtirish'
        btn_color = '#34c759'
        pill_bg = 'rgba(0,0,0,0.06)'
        pill_color = '#48484a'
    else:
        product.product_status = 'active'
        new_label = 'Faol'
        btn_label = "O'chirish"
        btn_color = '#ff3b30'
        pill_bg = 'rgba(52,199,89,0.12)'
        pill_color = '#15803d'
    product.save()

    is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'
    if is_ajax:
        return JsonResponse({
            'success': True,
            'new_status': product.product_status,
            'new_label': new_label,
            'btn_label': btn_label,
            'btn_color': btn_color,
            'pill_bg': pill_bg,
            'pill_color': pill_color,
        })

    messages.success(request, f"'{product.product_name}' {new_label.lower()} qilindi.")
    return redirect('manager_product_list')

from .forms import ProductForm
from apps.catalog.models import ProductImage, ProductVariant
from apps.warehouse.models import Warehouse, Inventory, InventoryMovement
from django.utils.text import slugify

@admin_required
def product_add(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.seller = request.user
            if not product.slug:
                product.slug = slugify(product.product_name)
            product.save()
            
            image_file = request.FILES.get('image')
            if image_file:
                ProductImage.objects.create(
                    product=product,
                    image_url=image_file,
                    is_primary=True
                )
                
            gallery_images = request.FILES.getlist('gallery_images')
            for g_img in gallery_images:
                ProductImage.objects.create(
                    product=product,
                    image_url=g_img,
                    is_primary=False
                )
                
            # Handle Variants
            v_names = request.POST.getlist('variant_name[]')
            v_prices = request.POST.getlist('variant_price[]')
            v_stocks = request.POST.getlist('variant_stock[]')
            for i, (name, price, stock) in enumerate(zip(v_names, v_prices, v_stocks)):
                if name.strip():
                    variant = ProductVariant.objects.create(
                        product=product,
                        variant_name=name.strip(),
                        price_adjustment=price if price else 0,
                        stock_quantity=stock if stock else 0
                    )
                    
                    # Save variant-specific images
                    v_images = request.FILES.getlist(f'variant_images_{i}')
                    for v_img in v_images:
                        ProductImage.objects.create(
                            product=product,
                            variant=variant,
                            image_url=v_img,
                            is_primary=False
                        )
                
            # Handle Inventory
            stock_qty = form.cleaned_data.get('initial_stock', 0)
            if stock_qty > 0:
                warehouse, _ = Warehouse.objects.get_or_create(
                    warehouse_name="Asosiy Ombor",
                    defaults={'is_active': True}
                )
                inventory = Inventory.objects.create(
                    product=product,
                    warehouse=warehouse,
                    quantity_available=stock_qty
                )
                InventoryMovement.objects.create(
                    inventory=inventory,
                    movement_type='in',
                    quantity=stock_qty,
                    created_by=request.user,
                    reference_type='Initial Stock'
                )

            messages.success(request, f"'{product.product_name}' muvaffaqiyatli markazga qo'shildi.")
            return redirect('manager_product_list')
    else:
        form = ProductForm()
    
    return render(request, 'manager/product_form.html', {
        'form': form,
        'title': 'Yangi Mahsulot',
        'is_edit': False
    })

@admin_required
def product_edit(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    
    # Pre-fill stock if it exists
    main_warehouse = Warehouse.objects.filter(warehouse_name="Asosiy Ombor").first()
    inventory = Inventory.objects.filter(product=product, warehouse=main_warehouse).first() if main_warehouse else None
    current_stock = inventory.quantity_available if inventory else 0

    gallery_images = product.images.filter(is_primary=False, variant__isnull=True)
    
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            product = form.save()
            
            image_file = request.FILES.get('image')
            if image_file:
                old_img = product.images.filter(is_primary=True).first()
                if old_img:
                    old_img.delete()
                
                ProductImage.objects.create(
                    product=product,
                    image_url=image_file,
                    is_primary=True
                )
            
            # Delete selected gallery images
            deleted_ids = request.POST.getlist('delete_gallery_images')
            if deleted_ids:
                product.images.filter(id__in=deleted_ids).delete()
                
            # Add new gallery images
            new_gallery_images = request.FILES.getlist('gallery_images')
            for g_img in new_gallery_images:
                ProductImage.objects.create(
                    product=product,
                    image_url=g_img,
                    is_primary=False
                )
            
            # Delete selected variant images
            deleted_v_ids = request.POST.getlist('delete_variant_image[]')
            if deleted_v_ids:
                ProductImage.objects.filter(id__in=deleted_v_ids).delete()

            # Handle Variants Updates
            v_ids = request.POST.getlist('variant_id[]')
            v_names = request.POST.getlist('variant_name[]')
            v_prices = request.POST.getlist('variant_price[]')
            v_stocks = request.POST.getlist('variant_stock[]')
            
            kept_variant_ids = set()
            for i, (vid, name, price, stock) in enumerate(zip(v_ids, v_names, v_prices, v_stocks)):
                name = name.strip()
                if not name: continue
                p_adj = price if price else 0
                s_qty = stock if stock else 0
                
                variant = None
                if vid and vid != 'new':
                    try:
                        variant = ProductVariant.objects.get(id=vid, product=product)
                        variant.variant_name = name
                        variant.price_adjustment = p_adj
                        variant.stock_quantity = s_qty
                        variant.save()
                        kept_variant_ids.add(variant.id)
                    except ProductVariant.DoesNotExist:
                        pass
                else:
                    variant = ProductVariant.objects.create(
                        product=product,
                        variant_name=name,
                        price_adjustment=p_adj,
                        stock_quantity=s_qty
                    )
                    kept_variant_ids.add(variant.id)
                
                # Handle new images for this variant (both for existing and new variants)
                if variant:
                    v_images = request.FILES.getlist(f'variant_images_{i}')
                    for v_img in v_images:
                        ProductImage.objects.create(
                            product=product,
                            variant=variant,
                            image_url=v_img,
                            is_primary=False
                        )
            
            # Delete removed variants
            product.variants.exclude(id__in=kept_variant_ids).delete()
                
            # Handle Inventory Updates
            new_stock = form.cleaned_data.get('initial_stock', 0)
            if new_stock != current_stock:
                if not main_warehouse:
                    main_warehouse, _ = Warehouse.objects.get_or_create(warehouse_name="Asosiy Ombor", defaults={'is_active': True})
                
                if not inventory:
                    inventory = Inventory.objects.create(product=product, warehouse=main_warehouse, quantity_available=0)
                
                difference = new_stock - inventory.quantity_available
                inventory.quantity_available = new_stock
                inventory.save()
                
                movement_type = 'in' if difference > 0 else 'out'
                if current_stock > 0 and difference != current_stock:
                    movement_type = 'adjustment'
                    
                InventoryMovement.objects.create(
                    inventory=inventory,
                    movement_type=movement_type,
                    quantity=abs(difference),
                    created_by=request.user,
                    reference_type='Manual Edit'
                )

            messages.success(request, f"'{product.product_name}' haqida ma'lumotlar saqlandi.")
            return redirect('manager_product_list')
    else:
        form = ProductForm(instance=product, initial={'initial_stock': current_stock})
    
    primary_image = product.images.filter(is_primary=True).first()
    
    return render(request, 'manager/product_form.html', {
        'form': form,
        'product': product,
        'primary_image': primary_image,
        'gallery_images': gallery_images,
        'variants': product.variants.all(),
        'title': f"{product.product_name} tahrirlash",
        'is_edit': True
    })


# ─────────────────────────────────────────
#  Users
# ─────────────────────────────────────────

@admin_required
def user_list(request):
    user_type_filter = request.GET.get('type', '')
    query = request.GET.get('q', '')

    users = CustomUser.objects.order_by('-date_joined')

    if user_type_filter:
        if user_type_filter == 'admin':
            users = users.filter(Q(user_type='admin') | Q(is_superuser=True))
        else:
            users = users.filter(user_type=user_type_filter)
    if query:
        users = users.filter(
            Q(username__icontains=query) |
            Q(email__icontains=query) |
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query)
        )

    # Counts (Dynamic based on search)
    count_qs = CustomUser.objects.all()
    if query:
        count_qs = count_qs.filter(
            Q(username__icontains=query) |
            Q(email__icontains=query) |
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query)
        )

    user_counts = {
        'all': count_qs.count(),
        'customer': count_qs.filter(user_type='customer').count(),
        'seller': count_qs.filter(user_type='seller').count(),
        'admin': count_qs.filter(Q(user_type='admin') | Q(is_superuser=True)).count(),
    }

    context = {
        'users': users,
        'user_type_filter': user_type_filter,
        'query': query,
        'user_counts': user_counts,
    }
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        from django.template.loader import render_to_string
        from django.http import JsonResponse
        html = render_to_string('manager/user_list_rows.html', context, request=request)
        return JsonResponse({
            'html': html,
            'user_counts': user_counts
        })

    return render(request, 'manager/user_list.html', context)


@admin_required
def user_detail(request, user_id):
    from django.db.models import Sum, Count
    from apps.orders.models import Order
    
    user = get_object_or_404(CustomUser, id=user_id)
    addresses = user.addresses.all()
    
    # User's orders
    user_orders = Order.objects.filter(user=user).order_by('-created_at')
    
    # Quick statistics
    total_orders = user_orders.count()
    completed_orders = user_orders.filter(order_status='delivered').count()
    total_spent = user_orders.filter(order_status='delivered').aggregate(total=Sum('total_amount'))['total'] or 0
    cancelled_orders = user_orders.filter(order_status__in=['cancelled', 'refunded']).count()
    
    context = {
        'target_user': user,
        'addresses': addresses,
        'user_orders': user_orders[:10], # Show up to 10 recent orders
        'total_orders': total_orders,
        'completed_orders': completed_orders,
        'total_spent': total_spent,
        'cancelled_orders': cancelled_orders,
    }
    
    return render(request, 'manager/user_detail.html', context)


@admin_required
def user_toggle_status(request, user_id):
    from django.http import JsonResponse
    user = get_object_or_404(CustomUser, id=user_id)
    if user.account_status == 'active':
        user.account_status = 'suspended'
        msg = f"'{user.username}' bloklandi."
        pill_txt = 'Bloklangan'
        pill_bg = 'rgba(255,59,48,0.1)'
        pill_color = '#ff3b30'
        btn_txt = 'Faollash'
        btn_bg = 'rgba(52,199,89,0.12)'
        btn_color = '#15803d'
    else:
        user.account_status = 'active'
        msg = f"'{user.username}' faollashtirildi."
        pill_txt = 'Faol'
        pill_bg = 'rgba(52,199,89,0.12)'
        pill_color = '#15803d'
        btn_txt = 'Bloklash'
        btn_bg = 'rgba(255,59,48,0.1)'
        btn_color = '#ff3b30'
    user.save()

    is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'
    if is_ajax:
        return JsonResponse({
            'success': True,
            'message': msg,
            'pill_txt': pill_txt,
            'pill_bg': pill_bg,
            'pill_color': pill_color,
            'btn_txt': btn_txt,
            'btn_bg': btn_bg,
            'btn_color': btn_color,
        })

    messages.success(request, msg)
    return redirect('manager_user_list')


# ─────────────────────────────────────────
#  Warehouse & Inventory
# ─────────────────────────────────────────

@admin_required
def inventory_list(request):
    query = request.GET.get('q', '').strip()
    stock_status = request.GET.get('status', 'all')
    inventory_items = Inventory.objects.select_related('product', 'warehouse', 'variant', 'product__category').order_by('product__product_name')
    
    if query:
        inventory_items = inventory_items.filter(
            Q(product__product_name__icontains=query) |
            Q(product__sku__icontains=query) |
            Q(variant__sku__icontains=query) |
            Q(variant__variant_name__icontains=query)
        ).distinct()

    if stock_status == 'low':
        inventory_items = inventory_items.filter(quantity_available__gt=0, quantity_available__lte=5)
    elif stock_status == 'out':
        inventory_items = inventory_items.filter(quantity_available__lte=0)

    # Calculate filtered stats for the top cards
    current_out_of_stock = inventory_items.filter(quantity_available__lte=0).count()
    current_low_stock = inventory_items.filter(quantity_available__gt=0, quantity_available__lte=5).count()
    current_products_count = inventory_items.values('product').distinct().count()
    
    # Calculate Total Inventory Value and individual item totals
    total_inventory_value = 0
    for item in inventory_items:
        price = item.product.base_price
        if item.variant:
            price += item.variant.price_adjustment
        
        item.current_price = price
        item.row_total = price * item.quantity_available if item.quantity_available > 0 else 0
        
        # Formatted versions for template
        item.current_price_formatted = f"{int(price):,}".replace(",", " ")
        item.row_total_formatted = f"{int(item.row_total):,}".replace(",", " ")
        
        if item.quantity_available > 0:
            total_inventory_value += item.row_total

    # Format values for display (e.g. 1 125 330 000)
    total_inventory_value_formatted = f"{int(total_inventory_value):,}".replace(",", " ")
    
    context = {
        'inventory_items': inventory_items,
        'total_products': current_products_count,
        'out_of_stock_count': current_out_of_stock,
        'low_stock_count': current_low_stock,
        'total_inventory_value': total_inventory_value,
        'total_inventory_value_formatted': total_inventory_value_formatted,
        'search_query': query,
        'current_status': stock_status,
    }
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        from django.template.loader import render_to_string
        from django.http import JsonResponse
        html = render_to_string('manager/inventory_list_partial.html', context, request=request)
        return JsonResponse({
            'html': html,
            'metrics': {
                'total_products': current_products_count,
                'total_value': total_inventory_value_formatted,
                'low_stock': current_low_stock,
                'out_stock': current_out_of_stock
            }
        })

    return render(request, 'manager/inventory_list.html', context)


# ─────────────────────────────────────────
#  Storefront & CMS (Hero and Categories)
# ─────────────────────────────────────────

@admin_required
def storefront_settings(request):
    import logging, traceback
    logger = logging.getLogger(__name__)
    from apps.catalog.models import HeroSection
    from apps.accounts.models import SiteSettings
    from .forms import HeroSectionForm, SiteSettingsForm

    hero = HeroSection.get_instance()
    site_settings = SiteSettings.get_settings()

    if request.method == 'POST':
        hero_form = HeroSectionForm(request.POST, request.FILES, instance=hero, prefix='hero')
        site_form = SiteSettingsForm(request.POST, instance=site_settings, prefix='site')

        try:
            if hero_form.is_valid() and site_form.is_valid():
                hero_form.save()
                site_form.save()
                messages.success(request, "Sayt sozlamalari muvaffaqiyatli saqlandi.")
                return redirect('manager_storefront')
            else:
                logger.error(f"Storefront form errors - hero: {hero_form.errors}, site: {site_form.errors}")
        except Exception as e:
            logger.error(f"Storefront POST error: {e}\n{traceback.format_exc()}")
            messages.error(request, f"Xatolik: {str(e)}")
    else:
        hero_form = HeroSectionForm(instance=hero, prefix='hero')
        site_form = SiteSettingsForm(instance=site_settings, prefix='site')

    return render(request, 'manager/storefront_settings.html', {
        'hero_form': hero_form,
        'site_form': site_form,
        'hero': hero,
        'site_settings': site_settings
    })


@admin_required
def category_list(request):
    from apps.catalog.models import Category
    categories = Category.objects.all().order_by('category_name')
    return render(request, 'manager/category_list.html', {'categories': categories})


@admin_required
def category_add(request):
    from .forms import CategoryForm
    from django.utils.text import slugify
    if request.method == 'POST':
        form = CategoryForm(request.POST, request.FILES)
        if form.is_valid():
            cat = form.save(commit=False)
            if not cat.slug:
                cat.slug = slugify(cat.category_name)
            cat.save()
            messages.success(request, "Yangi kategoriya qo'shildi.")
            return redirect('manager_category_list')
    else:
        form = CategoryForm()
        
    return render(request, 'manager/category_form.html', {'form': form, 'is_edit': False})


@admin_required
def category_edit(request, category_id):
    from apps.catalog.models import Category
    from .forms import CategoryForm
    
    category = get_object_or_404(Category, id=category_id)
    if request.method == 'POST':
        form = CategoryForm(request.POST, request.FILES, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, "Kategoriya ma'lumotlari yangilandi.")
            return redirect('manager_category_list')
    else:
        form = CategoryForm(instance=category)
        
    return render(request, 'manager/category_form.html', {'form': form, 'category': category, 'is_edit': True})

@admin_required
def brand_list(request):
    from apps.catalog.models import Brand
    brands = Brand.objects.all().order_by('brand_name')
    return render(request, 'manager/brand_list.html', {'brands': brands})

@admin_required
def brand_add(request):
    from .forms import BrandForm
    if request.method == 'POST':
        form = BrandForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Yangi brend qo'shildi.")
            return redirect('manager_brand_list')
    else:
        form = BrandForm()
    return render(request, 'manager/brand_form.html', {'form': form, 'is_edit': False})

@admin_required
def brand_edit(request, brand_id):
    from apps.catalog.models import Brand
    from .forms import BrandForm
    brand = get_object_or_404(Brand, id=brand_id)
    if request.method == 'POST':
        form = BrandForm(request.POST, request.FILES, instance=brand)
        if form.is_valid():
            form.save()
            messages.success(request, "Brend ma'lumotlari yangilandi.")
            return redirect('manager_brand_list')
    else:
        form = BrandForm(instance=brand)
    return render(request, 'manager/brand_form.html', {'form': form, 'brand': brand, 'is_edit': True})


# ─────────────────────────────────────────
# CREDIT (NASIYA) MANAGEMENT
# ─────────────────────────────────────────

@admin_required
def credit_list(request):
    from apps.orders.models import Order
    from django.db.models import Q, Sum, F
    from django.utils import timezone
    
    query = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', 'all') # all, active, overdue, paid
    now_date = timezone.now().date()

    credits = Order.objects.filter(order_type='credit').order_by('-created_at')

    # Basic search
    if query:
        credits = credits.filter(
            Q(order_number__icontains=query) |
            Q(delivery_full_name__icontains=query) |
            Q(user__first_name__icontains=query) |
            Q(user__username__icontains=query) |
            Q(user__phone__icontains=query)
        )

    # Status counts (Global relative to search)
    status_counts = {
        'all': credits.count(),
        'active': credits.filter(due_date__gte=now_date).exclude(payment_status='paid').count(),
        'overdue': credits.filter(due_date__lt=now_date).exclude(payment_status='paid').count(),
        'paid': credits.filter(payment_status='paid').count(),
    }

    # Apply status filter to list
    if status_filter == 'active':
        credits = credits.filter(due_date__gte=now_date).exclude(payment_status='paid')
    elif status_filter == 'overdue':
        credits = credits.filter(due_date__lt=now_date).exclude(payment_status='paid')
    elif status_filter == 'paid':
        credits = credits.filter(payment_status='paid')

    # Calculate financial metrics for the CURRENT view (filtered)
    total_given = credits.aggregate(s=Sum('total_amount'))['s'] or 0
    total_paid = credits.aggregate(s=Sum('paid_amount'))['s'] or 0
    total_debt = total_given - total_paid
    
    # Muddati o'tgan qarz specifically
    overdue_q = Q(due_date__lt=now_date) & ~Q(payment_status='paid')
    # Use aggregation on the original queryset to get overdue amount regardless of current tab
    # BUT the user said "tabs stay", usually metrics are for the whole search result.
    # I'll calculate it based on ALL credits in the search result for the cards.
    # Wait, the plan was the current visible subset.
    
    # Actually, for Apple style, cards should probably represent the current tabbing.
    overdue_amount = credits.filter(overdue_q).aggregate(
        s=Sum(F('total_amount') - F('paid_amount'))
    )['s'] or 0
    
    # Format for display
    def fmt(val): return f"{int(val):,}".replace(",", " ")
    
    metrics = {
        'total_given': fmt(total_given),
        'total_paid': fmt(total_paid),
        'total_debt': fmt(total_debt),
        'overdue_amount': fmt(overdue_amount),
    }

    # Prepare items with dynamic flags
    for c in credits:
        is_paid = (c.payment_status == 'paid')
        is_overdue = (not is_paid and c.due_date and c.due_date < now_date)
        c.is_overdue_flag = is_overdue
        c.status_class = 'paid' if is_paid else ('overdue' if is_overdue else 'active')
        c.remaining_amount = max(c.total_amount - c.paid_amount, 0)
        c.total_amount_fmt = fmt(c.total_amount)
        c.paid_amount_fmt = fmt(c.paid_amount)
        c.remaining_amount_fmt = fmt(c.remaining_amount)

    context = {
        'credits': credits,
        'search_query': query,
        'current_status': status_filter,
        'status_counts': status_counts,
        'metrics': metrics,
    }

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        from django.template.loader import render_to_string
        from django.http import JsonResponse
        html = render_to_string('manager/credit_list_partial.html', context, request=request)
        return JsonResponse({
            'html': html,
            'status_counts': status_counts,
            'metrics': metrics
        })

    return render(request, 'manager/credit_list.html', context)

@admin_required
def credit_add(request):
    from apps.orders.models import Order, OrderItem
    from apps.catalog.models import Product, ProductVariant
    import json
    
    if request.method == 'POST':
        # Admin form submission for new Nasiya
        client_name = request.POST.get('client_name')
        client_phone = request.POST.get('client_phone')
        due_date = request.POST.get('due_date')
        notes = request.POST.get('notes', '')
        items_json = request.POST.get('items_json') # e.g. [{"product_id": 1, "variant_id": null, "qty": 2, "price": 10000}]
        initial_payment = request.POST.get('initial_payment', '0')

        if not client_name or not due_date or not items_json:
            messages.error(request, "Iltimos, barcha majburiy maydonlarni to'ldiring!")
            return redirect('manager_credit_add')

        # We need a user to tie this order to. Use request.user (admin) or a "Walk-in Customer" dummy.
        # It's better to log the seller, so we use request.user.
        user = request.user
        
        try:
            items_data = json.loads(items_json)
        except:
            items_data = []
            
        if not items_data:
            messages.error(request, "Kamida bitta tovar tanlanishi shart!")
            return redirect('manager_credit_add')

        # Create the Order
        order = Order.objects.create(
            user=user,
            order_type='credit',
            order_status='pending', # Could be delivered right away for Nasiya
            payment_status='pending',
            payment_method='credit',
            due_date=due_date,
            delivery_full_name=client_name,
            delivery_phone=client_phone,
            delivery_notes=notes,
        )

        total_amount = 0
        from decimal import Decimal
        for item in items_data:
            p_id = item.get('product_id')
            v_id = item.get('variant_id')
            qty = int(item.get('qty', 1))
            price_str = str(item.get('price', '0')).replace(' ', '').replace(',', '')
            price = Decimal(price_str)
            
            product = Product.objects.get(pk=p_id)
            variant = ProductVariant.objects.get(pk=v_id) if v_id else None
            
            subtotal = price * qty
            total_amount += subtotal
            
            OrderItem.objects.create(
                order=order,
                product=product,
                variant=variant,
                quantity=qty,
                unit_price=price,
                subtotal=subtotal
            )
            
            # Deduct from inventory
            from apps.warehouse.models import Warehouse, Inventory, InventoryMovement
            main_warehouse = Warehouse.objects.filter(is_active=True).first()
            if main_warehouse:
                inventory_obj = Inventory.objects.filter(product=product, variant=variant, warehouse=main_warehouse).first()
                if inventory_obj:
                    inventory_obj.quantity_available -= qty
                    inventory_obj.save()
                    
                    InventoryMovement.objects.create(
                        inventory=inventory_obj,
                        movement_type='out',
                        quantity=qty,
                        reference_type='order',
                        reference_id=order.id,
                        created_by=request.user
                    )
            
        order.subtotal = total_amount
        order.total_amount = total_amount
        order.save()
        
        # Add initial payment
        try:
            paid = Decimal(initial_payment.replace(' ', '').replace(',', ''))
            if paid > 0:
                from apps.orders.models import PaymentTransaction
                PaymentTransaction.objects.create(
                    order=order,
                    amount=paid,
                    payment_method='cash',  # Or whatever they hand over
                    status='completed',
                    transaction_reference='Boshlang\'ich to\'lov'
                )
                order.recalculate_paid()
        except:
            pass
            
        messages.success(request, f"Nasiya shartnomasi yaratildi: {order.order_number}")
        return redirect('manager_order_detail', order_id=order.id)
        
    products = Product.objects.all().prefetch_related('variants')
    return render(request, 'manager/credit_form.html', {'products': products})

@admin_required
def credit_delete(request, credit_id):
    order = get_object_or_404(Order, id=credit_id)
    if order.order_type != 'credit':
        messages.error(request, "Bu buyurtma nasiya emas!")
        return redirect('manager_credit_list')
        
    if request.method == 'POST':
        # Add inventory back
        from apps.warehouse.models import InventoryMovement
        for item in order.items.all():
            if item.variant:
                inventory_obj = item.variant.inventory.first()
            else:
                inventory_obj = item.product.inventory.first()
                
            if inventory_obj:
                inventory_obj.quantity_available += item.quantity
                inventory_obj.save()
                InventoryMovement.objects.create(
                    inventory=inventory_obj,
                    movement_type='return',
                    quantity=item.quantity,
                    reference_type='order_delete',
                    reference_id=order.id,
                    created_by=request.user,
                    notes="Nasiya o'chirildi, tovar zaxiraga qaytdi"
                )
        
        order.delete()
        messages.success(request, "Nasiya muvaffaqiyatli o'chirildi (Tovar zaxiraga qaytdi).")
        
    return redirect('manager_credit_list')
