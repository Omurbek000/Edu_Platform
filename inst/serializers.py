from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken

from .models import (
    UserProfile, Teacher, Student, Links, Category, Course,
    Lesson, Assignment, Exam, Question, Answers,
    Certificate, CourseReview, Cart, CartItem
)


def _auth_payload(user):
    refresh = RefreshToken.for_user(user)
    return {
        'user': {
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'full_name': user.full_name,
            'role': user.role,
        },
        'access': str(refresh.access_token),
        'refresh': str(refresh),
    }


def _validate_passwords(data):
    if data['password'] != data['password2']:
        raise serializers.ValidationError({'password': 'Пароли не совпадают'})
    try:
        validate_password(data['password'])
    except DjangoValidationError as exc:
        raise serializers.ValidationError({'password': exc.messages})
    return data


def _ensure_course_owner(serializer, course):
    request = serializer.context.get('request')
    teacher = Teacher.objects.filter(teacher=request.user).first() if request else None
    if teacher is None or course.created_by_id != teacher.id:
        raise serializers.ValidationError(
            {'course': 'Можно управлять контентом только своих курсов.'}
        )
    return course


# ==================== AUTH SERIALIZERS ====================

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    password2 = serializers.CharField(write_only=True)

    class Meta:
        model = UserProfile
        fields = ['username', 'email', 'password', 'password2', 'full_name']

    def validate(self, data):
        return _validate_passwords(data)

    def create(self, validated_data):
        validated_data.pop('password2')
        return UserProfile.objects.create_user(role='Client', **validated_data)

    def to_representation(self, instance):
        return _auth_payload(instance)


class TeacherRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    password2 = serializers.CharField(write_only=True)
    bio = serializers.CharField()
    experience = serializers.IntegerField(default=1)

    class Meta:
        model = UserProfile
        fields = ['username', 'email', 'password', 'password2', 'full_name', 'bio', 'experience']

    def validate(self, data):
        return _validate_passwords(data)

    def create(self, validated_data):
        validated_data.pop('password2')
        bio = validated_data.pop('bio')
        experience = validated_data.pop('experience')
        user = UserProfile.objects.create_user(
            **validated_data,
            role='Teacher'
        )
        Teacher.objects.create(
            teacher=user,
            bio=bio,
            experience=experience,
            teacher_role='Teacher'
        )
        return user

    def to_representation(self, instance):
        return _auth_payload(instance)


class StudentRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    password2 = serializers.CharField(write_only=True)

    class Meta:
        model = UserProfile
        fields = ['username', 'email', 'password', 'password2', 'full_name']

    def validate(self, data):
        return _validate_passwords(data)

    def create(self, validated_data):
        validated_data.pop('password2')
        user = UserProfile.objects.create_user(
            **validated_data,
            role='Client'
        )
        Student.objects.create(
            student=user,
            student_role='Client'
        )
        return user

    def to_representation(self, instance):
        return _auth_payload(instance)


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        user = authenticate(username=data['username'], password=data['password'])
        if user and user.is_active:
            return user
        raise serializers.ValidationError('Неверные учетные данные')

    def to_representation(self, instance):
        return _auth_payload(instance)


class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField()

    def validate(self, data):
        self.token = data['refresh']
        return data

    def save(self, **kwargs):
        try:
            token = RefreshToken(self.token)
            token.blacklist()
        except Exception:
            raise serializers.ValidationError({'detail': 'Недействительный или уже отозванный токен'})


# ==================== USER PROFILE ====================

class UserProfileListSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ["id", "full_name", "profile_picture", "role"]


class UserProfileDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ["id", "username", "email", "full_name", "profile_picture", "role"]


# ==================== TEACHER ====================

class TeacherListSerializer(serializers.ModelSerializer):
    teacher = UserProfileListSerializer(read_only=True)

    class Meta:
        model = Teacher
        fields = ["id", "teacher", "experience", "teacher_role", "is_verified"]


class TeacherDetailSerializer(serializers.ModelSerializer):
    teacher = UserProfileDetailSerializer(read_only=True)

    class Meta:
        model = Teacher
        fields = ["id", "teacher", "experience", "teacher_role", "bio", "is_verified"]


# ==================== STUDENT ====================

class StudentListSerializer(serializers.ModelSerializer):
    student = UserProfileListSerializer(read_only=True)

    class Meta:
        model = Student
        fields = ["id", "student", "student_role"]


class StudentDetailSerializer(serializers.ModelSerializer):
    student = UserProfileDetailSerializer(read_only=True)

    class Meta:
        model = Student
        fields = ["id", "student", "student_role"]


# ==================== LINKS ====================

class LinksListSerializer(serializers.ModelSerializer):
    student = StudentListSerializer(read_only=True)

    class Meta:
        model = Links
        fields = ["id", "student", "links_url"]


class LinksDetailSerializer(serializers.ModelSerializer):
    student = StudentDetailSerializer(read_only=True)

    class Meta:
        model = Links
        fields = ["id", "student", "links_url"]


# ==================== CATEGORY ====================

class CategoryListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "category_name"]


class CategoryDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "category_name"]


# ==================== COURSE ====================

class CourseListSerializer(serializers.ModelSerializer):
    category = CategoryListSerializer(read_only=True)
    created_by = TeacherListSerializer(read_only=True)

    class Meta:
        model = Course
        fields = ["id", "course_name", "level", "price", "category", "created_by"]


class CourseDetailSerializer(serializers.ModelSerializer):
    category = CategoryDetailSerializer(read_only=True)
    created_by = TeacherDetailSerializer(read_only=True)

    class Meta:
        model = Course
        fields = ["id", "course_name", "description", "level", "price", "category", "created_by", "created_at", "updated_at"]


class CourseWriteSerializer(serializers.ModelSerializer):
    category = serializers.PrimaryKeyRelatedField(queryset=Category.objects.all())

    class Meta:
        model = Course
        fields = ["course_name", "description", "level", "price", "category"]

    def to_representation(self, instance):
        return CourseDetailSerializer(instance, context=self.context).data


# ==================== LESSON ====================

class LessonListSerializer(serializers.ModelSerializer):
    course = CourseListSerializer(read_only=True)

    class Meta:
        model = Lesson
        fields = ["id", "name_lesson", "course"]


class LessonDetailSerializer(serializers.ModelSerializer):
    course = CourseDetailSerializer(read_only=True)

    class Meta:
        model = Lesson
        fields = ["id", "name_lesson", "course", "video_url", "content"]


class LessonWriteSerializer(serializers.ModelSerializer):
    course = serializers.PrimaryKeyRelatedField(queryset=Course.objects.all())

    class Meta:
        model = Lesson
        fields = ["name_lesson", "video_url", "content", "course"]

    def validate_course(self, course):
        return _ensure_course_owner(self, course)

    def to_representation(self, instance):
        return LessonDetailSerializer(instance, context=self.context).data


# ==================== ASSIGNMENT ====================

class AssignmentListSerializer(serializers.ModelSerializer):
    course = CourseListSerializer(read_only=True)

    class Meta:
        model = Assignment
        fields = ["id", "name_assignment", "course", "due_date"]


class AssignmentDetailSerializer(serializers.ModelSerializer):
    course = CourseDetailSerializer(read_only=True)
    students = StudentListSerializer(many=True, read_only=True)

    class Meta:
        model = Assignment
        fields = ["id", "name_assignment", "description", "due_date", "course", "students"]


class AssignmentWriteSerializer(serializers.ModelSerializer):
    course = serializers.PrimaryKeyRelatedField(queryset=Course.objects.all())
    students = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Student.objects.all(), required=False
    )

    class Meta:
        model = Assignment
        fields = ["name_assignment", "description", "due_date", "course", "students"]

    def validate_course(self, course):
        return _ensure_course_owner(self, course)

    def to_representation(self, instance):
        return AssignmentDetailSerializer(instance, context=self.context).data


# ==================== EXAM ====================

class ExamListSerializer(serializers.ModelSerializer):
    course = CourseListSerializer(read_only=True)

    class Meta:
        model = Exam
        fields = ["id", "name_exam", "course"]


class ExamDetailSerializer(serializers.ModelSerializer):
    course = CourseDetailSerializer(read_only=True)

    class Meta:
        model = Exam
        fields = ["id", "name_exam", "course", "passing_score", "duration"]


class ExamWriteSerializer(serializers.ModelSerializer):
    course = serializers.PrimaryKeyRelatedField(queryset=Course.objects.all())

    class Meta:
        model = Exam
        fields = ["name_exam", "passing_score", "duration", "course"]

    def validate_course(self, course):
        return _ensure_course_owner(self, course)

    def to_representation(self, instance):
        return ExamDetailSerializer(instance, context=self.context).data


# ==================== QUESTION ====================

class QuestionListSerializer(serializers.ModelSerializer):
    exam = ExamListSerializer(read_only=True)

    class Meta:
        model = Question
        fields = ["id", "name_question", "exam"]


class QuestionDetailSerializer(serializers.ModelSerializer):
    exam = ExamDetailSerializer(read_only=True)

    class Meta:
        model = Question
        fields = ["id", "name_question", "exam", "text"]


class QuestionWriteSerializer(serializers.ModelSerializer):
    exam = serializers.PrimaryKeyRelatedField(queryset=Exam.objects.all())

    class Meta:
        model = Question
        fields = ["name_question", "text", "exam"]

    def validate_exam(self, exam):
        _ensure_course_owner(self, exam.course)
        return exam

    def to_representation(self, instance):
        return QuestionDetailSerializer(instance, context=self.context).data


# ==================== ANSWERS ====================

class AnswersListSerializer(serializers.ModelSerializer):
    questions = QuestionListSerializer(read_only=True)

    class Meta:
        model = Answers
        fields = ["id", "questions", "answer_text"]


class AnswersDetailSerializer(serializers.ModelSerializer):
    questions = QuestionDetailSerializer(read_only=True)

    class Meta:
        model = Answers
        fields = ["id", "questions", "answer_text"]


class AnswersWriteSerializer(serializers.ModelSerializer):
    questions = serializers.PrimaryKeyRelatedField(queryset=Question.objects.all())

    class Meta:
        model = Answers
        fields = ["answer_text", "true_answers", "questions"]

    def validate_questions(self, question):
        _ensure_course_owner(self, question.exam.course)
        return question

    def to_representation(self, instance):
        return AnswersDetailSerializer(instance, context=self.context).data


# ==================== CERTIFICATE ====================

class CertificateListSerializer(serializers.ModelSerializer):
    student = StudentListSerializer(read_only=True)
    course = CourseListSerializer(read_only=True)

    class Meta:
        model = Certificate
        fields = ["id", "student", "course", "issued_at"]


class CertificateDetailSerializer(serializers.ModelSerializer):
    student = StudentDetailSerializer(read_only=True)
    course = CourseDetailSerializer(read_only=True)

    class Meta:
        model = Certificate
        fields = ["id", "student", "course", "issued_at", "certificate_url"]


# ==================== COURSE REVIEW ====================

class CourseReviewListSerializer(serializers.ModelSerializer):
    user = StudentListSerializer(read_only=True)
    course = CourseListSerializer(read_only=True)

    class Meta:
        model = CourseReview
        fields = ["id", "user", "course", "rating"]


class CourseReviewDetailSerializer(serializers.ModelSerializer):
    user = StudentDetailSerializer(read_only=True)
    course = CourseDetailSerializer(read_only=True)

    class Meta:
        model = CourseReview
        fields = ["id", "user", "course", "rating", "comment"]


class CourseReviewWriteSerializer(serializers.ModelSerializer):
    course = serializers.PrimaryKeyRelatedField(queryset=Course.objects.all())

    class Meta:
        model = CourseReview
        fields = ["course", "rating", "comment"]

    def validate(self, data):
        request = self.context['request']
        student = Student.objects.filter(student=request.user).first()
        if student is None:
            raise serializers.ValidationError('Профиль студента не найден.')
        if self.instance is None and CourseReview.objects.filter(
            user=student, course=data['course']
        ).exists():
            raise serializers.ValidationError(
                {'course': 'Вы уже оставили отзыв об этом курсе.'}
            )
        return data

    def create(self, validated_data):
        student = Student.objects.filter(
            student=self.context['request'].user
        ).first()
        return CourseReview.objects.create(user=student, **validated_data)

    def to_representation(self, instance):
        return CourseReviewDetailSerializer(instance, context=self.context).data


# ==================== CART ====================

class CartListSerializer(serializers.ModelSerializer):
    user = UserProfileListSerializer(read_only=True)

    class Meta:
        model = Cart
        fields = ["id", "user", "created_date"]


class CartItemListSerializer(serializers.ModelSerializer):
    cart = CartListSerializer(read_only=True)
    course = CourseListSerializer(read_only=True)

    class Meta:
        model = CartItem
        fields = ["id", "cart", "course"]


class CartDetailSerializer(serializers.ModelSerializer):
    user = UserProfileDetailSerializer(read_only=True)
    items = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = ["id", "user", "created_date", "items"]

    @extend_schema_field(CartItemListSerializer(many=True))
    def get_items(self, obj):
        return CartItemListSerializer(
            obj.cartitem_set.all(), many=True, context=self.context
        ).data


class CartWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cart
        fields = []

    def create(self, validated_data):
        cart, _ = Cart.objects.get_or_create(user=self.context['request'].user)
        return cart

    def to_representation(self, instance):
        return CartDetailSerializer(instance, context=self.context).data


# ==================== CART ITEM ====================

class CartItemDetailSerializer(serializers.ModelSerializer):
    cart = CartDetailSerializer(read_only=True)
    course = CourseDetailSerializer(read_only=True)

    class Meta:
        model = CartItem
        fields = ["id", "cart", "course"]


class CartItemWriteSerializer(serializers.ModelSerializer):
    course = serializers.PrimaryKeyRelatedField(queryset=Course.objects.all())

    class Meta:
        model = CartItem
        fields = ["course"]

    def create(self, validated_data):
        cart, _ = Cart.objects.get_or_create(user=self.context['request'].user)
        course = validated_data['course']
        if CartItem.objects.filter(cart=cart, course=course).exists():
            raise serializers.ValidationError({'course': 'Курс уже в корзине.'})
        return CartItem.objects.create(cart=cart, course=course)

    def to_representation(self, instance):
        return CartItemDetailSerializer(instance, context=self.context).data
