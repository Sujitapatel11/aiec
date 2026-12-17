from django.contrib import admin
from .models import (
    Lead, Questionnaire, Country, Course,
    StudentProfile, StudentIdSequence, ProcessStep, Payment, StudentDocument, Application, ApplicationOffer,
    CountryWorkflow, CountryWorkflowStep, ApplicationWorkflowProgress,
    CountryDocumentTemplate, CountryDocumentRequirement,
    Consultancy, ConsultancyMembership, ConsultancyDomain, ConsultancyWebsite,
    UrmiNexusEarlyAccessRequest, Plan, PlanEntitlement, Subscription, SubscriptionEvent,
)


# ── Leads ─────────────────────────────────────────────────────────────────

@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'email', 'phone', 'country_of_residence',
        'qualification', 'course_interest', 'recommended_country',
        'budget', 'status', 'source', 'created_at',
    ]
    list_filter = ['status', 'source', 'recommended_country']
    search_fields = ['name', 'email', 'phone', 'course_interest', 'recommended_country']
    list_editable = ['status']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Contact', {'fields': ('name', 'email', 'phone', 'country_of_residence')}),
        ('Academic Profile', {'fields': ('qualification', 'marks', 'english_score', 'budget', 'course_interest')}),
        ('AI Recommendation', {'fields': ('recommended_country', 'recommended_course')}),
        ('CRM', {'fields': ('status', 'source', 'notes', 'assigned_to', 'next_follow_up')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at')}),
    )


@admin.register(Questionnaire)
class QuestionnaireAdmin(admin.ModelAdmin):
    list_display = ['lead', 'education_level', 'field_of_interest', 'budget_range', 'created_at']
    search_fields = ['lead__name', 'field_of_interest']


@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'avg_tuition_usd', 'is_popular']
    list_editable = ['is_popular']


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['name', 'university', 'country', 'level', 'tuition_usd']
    list_filter = ['country', 'level']


# ── Student Management ────────────────────────────────────────────────────

class ProcessStepInline(admin.TabularInline):
    model = ProcessStep
    extra = 0
    fields = ['order', 'step_name', 'status', 'estimated_cost', 'due_date', 'completed_at', 'notes']
    readonly_fields = ['completed_at']
    ordering = ['order']


class StudentDocumentInline(admin.TabularInline):
    model = StudentDocument
    extra = 0
    fields = ['document_type', 'file_name', 'verification_status', 'uploaded_by', 'uploaded_at']
    readonly_fields = ['file_name', 'uploaded_by', 'uploaded_at']


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = [
        'student_id', 'full_name', 'phone', 'destination_country',
        'status', 'enrollment_date', 'enrolled_by', 'lead',
    ]
    list_filter  = ['status', 'destination_country', 'enrollment_date']
    search_fields = ['student_id', 'full_name', 'phone', 'user__username', 'user__email']
    readonly_fields = ['student_id', 'enrollment_date', 'created_at', 'updated_at']
    list_select_related = ['user', 'enrolled_by', 'lead']
    inlines = [ProcessStepInline, StudentDocumentInline]
    fieldsets = (
        ('Identity', {'fields': ('student_id', 'user', 'full_name', 'phone')}),
        ('Enrollment', {'fields': ('destination_country', 'status', 'enrolled_by', 'lead', 'notes')}),
        ('Timestamps', {'fields': ('enrollment_date', 'created_at', 'updated_at')}),
    )


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ['student', 'university_name', 'course_name', 'intake', 'status', 'applied_date', 'deadline']
    list_filter = ['status', 'country', 'intake']
    search_fields = ['student__full_name', 'student__student_id', 'university_name', 'course_name']
    list_select_related = ['student', 'course', 'country']


class CountryWorkflowStepInline(admin.TabularInline):
    model = CountryWorkflowStep
    extra = 0
    ordering = ['order']


@admin.register(CountryWorkflow)
class CountryWorkflowAdmin(admin.ModelAdmin):
    list_display = ['country', 'name', 'active', 'updated_at']
    list_filter = ['active', 'country']
    search_fields = ['country__name', 'name']
    list_select_related = ['country']
    inlines = [CountryWorkflowStepInline]


@admin.register(CountryWorkflowStep)
class CountryWorkflowStepAdmin(admin.ModelAdmin):
    list_display = ['workflow', 'order', 'name', 'required']
    list_filter = ['workflow__country', 'required']
    search_fields = ['workflow__name', 'workflow__country__name', 'name']
    list_select_related = ['workflow', 'workflow__country']


@admin.register(ApplicationWorkflowProgress)
class ApplicationWorkflowProgressAdmin(admin.ModelAdmin):
    list_display = ['application', 'workflow_step', 'completed', 'completed_at', 'completed_by']
    list_filter = ['completed', 'workflow_step__workflow__country']
    search_fields = ['application__student__full_name', 'application__university_name', 'workflow_step__name']
    list_select_related = ['application', 'workflow_step', 'completed_by']


class CountryDocumentRequirementInline(admin.TabularInline):
    model = CountryDocumentRequirement
    extra = 0
    ordering = ['order']


@admin.register(CountryDocumentTemplate)
class CountryDocumentTemplateAdmin(admin.ModelAdmin):
    list_display = ['country', 'name', 'active', 'updated_at']
    list_filter = ['active', 'country']
    search_fields = ['country__name', 'name']
    list_select_related = ['country']
    inlines = [CountryDocumentRequirementInline]


@admin.register(CountryDocumentRequirement)
class CountryDocumentRequirementAdmin(admin.ModelAdmin):
    list_display = ['template', 'order', 'document_type', 'label', 'required']
    list_filter = ['template__country', 'required']
    search_fields = ['template__name', 'template__country__name', 'document_type', 'label']
    list_select_related = ['template', 'template__country']


@admin.register(StudentIdSequence)
class StudentIdSequenceAdmin(admin.ModelAdmin):
    list_display = ['year', 'last_number']
    readonly_fields = ['year', 'last_number']

    def has_add_permission(self, request):
        return False  # sequences are auto-created by generate_student_id()

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser  # superadmin only — deleting breaks ID gen


@admin.register(ProcessStep)
class ProcessStepAdmin(admin.ModelAdmin):
    list_display  = ['student', 'order', 'step_name', 'status', 'estimated_cost', 'due_date']
    list_filter   = ['status']
    search_fields = ['student__full_name', 'student__student_id', 'step_name']
    readonly_fields = ['completed_at']
    list_select_related = ['student']


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display  = ['step', 'amount', 'payment_date', 'recorded_by', 'notes']
    list_filter   = ['payment_date']
    search_fields = ['step__student__full_name', 'step__step_name']
    readonly_fields = ['payment_date']
    list_select_related = ['step__student', 'recorded_by']


@admin.register(StudentDocument)
class StudentDocumentAdmin(admin.ModelAdmin):
    list_display  = [
        'student', 'document_type', 'file_name',
        'verification_status', 'uploaded_by', 'uploaded_at',
    ]
    list_filter   = ['verification_status', 'document_type']
    search_fields = ['student__full_name', 'student__student_id', 'file_name']
    readonly_fields = ['file_url', 'public_id', 'uploaded_at', 'verified_at']
    list_select_related = ['student', 'uploaded_by', 'verified_by']


@admin.register(ApplicationOffer)
class ApplicationOfferAdmin(admin.ModelAdmin):
    list_display = [
        'application', 'offer_type', 'acceptance_status', 'received_date',
        'response_deadline', 'tuition_fee', 'deposit_amount', 'deposit_deadline',
        'is_current', 'updated_at',
    ]
    list_filter = ['offer_type', 'acceptance_status', 'is_current']
    search_fields = [
        'application__university_name', 'application__course_name',
        'application__student__full_name', 'application__student__student_id',
        'offer_code',
    ]
    readonly_fields = ['created_at', 'updated_at']
    list_select_related = ['application', 'application__student', 'offer_document']


@admin.register(Consultancy)
class ConsultancyAdmin(admin.ModelAdmin):
    actions = ['approve_workspace_requests']

    @admin.action(description='Approve selected pending workspaces and activate owner accounts')
    def approve_workspace_requests(self, request, queryset):
        from django.db import transaction
        approved = 0
        for consultancy in queryset.filter(is_active=False):
            with transaction.atomic():
                consultancy.is_active = True
                consultancy.save(update_fields=['is_active', 'updated_at'])
                owners = ConsultancyMembership.objects.select_related('user').filter(
                    consultancy=consultancy, role='owner'
                )
                for membership in owners:
                    membership.is_active = True
                    membership.save(update_fields=['is_active'])
                    if not membership.user.is_active:
                        membership.user.is_active = True
                        membership.user.save(update_fields=['is_active'])
                approved += 1
        self.message_user(request, f'{approved} workspace(s) approved. Verify a custom domain before publishing the website.')

    list_display = ['name', 'slug', 'is_active', 'created_at']
    list_filter = ['is_active']
    search_fields = ['name', 'slug']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(ConsultancyMembership)
class ConsultancyMembershipAdmin(admin.ModelAdmin):
    list_display = ['consultancy', 'user', 'role', 'is_active', 'created_at']
    list_filter = ['role', 'is_active', 'consultancy']
    search_fields = ['consultancy__name', 'user__username', 'user__email']
    readonly_fields = ['created_at']


@admin.register(ConsultancyDomain)
class ConsultancyDomainAdmin(admin.ModelAdmin):
    list_display = ['domain', 'consultancy', 'is_verified', 'is_primary', 'created_at']
    list_filter = ['is_verified', 'is_primary']
    search_fields = ['domain', 'consultancy__name']
    readonly_fields = ['verification_token', 'created_at']


@admin.register(ConsultancyWebsite)
class ConsultancyWebsiteAdmin(admin.ModelAdmin):
    list_display = ['consultancy', 'is_published', 'updated_at']
    list_filter = ['is_published']
    search_fields = ['consultancy__name', 'contact_email']
    readonly_fields = ['updated_at']



@admin.register(UrmiNexusEarlyAccessRequest)
class UrmiNexusEarlyAccessRequestAdmin(admin.ModelAdmin):
    list_display = ['consultancy_name', 'contact_name', 'email', 'role', 'country', 'created_at']
    search_fields = ['consultancy_name', 'contact_name', 'email']
    list_filter = ['role', 'country', 'created_at']
    readonly_fields = [
        'contact_name', 'consultancy_name', 'email', 'role',
        'country', 'message', 'consented_at', 'created_at',
    ]
    ordering = ['-created_at']
    list_per_page = 50

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Plan)
class PlanAdmin(admin.ModelAdmin):
    list_display = ['key', 'name', 'currency', 'monthly_price', 'version', 'is_active']
    list_filter = ['is_active', 'currency']
    search_fields = ['key', 'name']


@admin.register(PlanEntitlement)
class PlanEntitlementAdmin(admin.ModelAdmin):
    list_display = ['plan', 'key', 'value']
    list_filter = ['plan']
    search_fields = ['key', 'plan__name']


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ['consultancy', 'plan', 'status', 'current_period_end', 'created_at']
    list_filter = ['status', 'plan']
    search_fields = ['consultancy__name', 'consultancy__slug', 'provider_subscription_id']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(SubscriptionEvent)
class SubscriptionEventAdmin(admin.ModelAdmin):
    list_display = ['subscription', 'event_type', 'source', 'created_at']
    list_filter = ['event_type', 'source']
    readonly_fields = ['subscription', 'event_type', 'source', 'idempotency_key', 'metadata', 'created_at']

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
