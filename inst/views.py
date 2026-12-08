from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics, permissions, status
from rest_framework.exceptions import ValidationError
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from .filters import CourseFilter
from .models import (
    UserProfile, Teacher, Student, Links, Category, Course,
    Lesson, Assignment, Exam, Question, Answers,
    Certificate, CourseReview, Cart, CartItem
)
from .permissions import (
    IsOwner, IsStudent, IsCourseOwner, IsCourseContentOwner, IsReviewOwner
)
from .serializers import (
    UserProfileListSerializer, UserProfileDetailSerializer,
    TeacherListSerializer, TeacherDetailSerializer,
    StudentListSerializer, StudentDetailSerializer,
    LinksListSerializer, LinksDetailSerializer,
    CategoryListSerializer, CategoryDetailSerializer,
    CourseListSerializer, CourseDetailSerializer, CourseWriteSerializer,
    LessonListSerializer, LessonDetailSerializer, LessonWriteSerializer,
    AssignmentListSerializer, AssignmentDetailSerializer, AssignmentWriteSerializer,
    ExamListSerializer, ExamDetailSerializer, ExamWriteSerializer,
    QuestionListSerializer, QuestionDetailSerializer, QuestionWriteSerializer,
    AnswersListSerializer, AnswersDetailSerializer, AnswersWriteSerializer,
    CertificateListSerializer, CertificateDetailSerializer,
    CourseReviewListSerializer, CourseReviewDetailSerializer, CourseReviewWriteSerializer,
    CartListSerializer, CartDetailSerializer, CartWriteSerializer,
    CartItemListSerializer, CartItemDetailSerializer, CartItemWriteSerializer,
    RegisterSerializer, TeacherRegisterSerializer, StudentRegisterSerializer,
    LoginSerializer, LogoutSerializer,
)


# ==================== AUTH VIEWS ====================

class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer


class TeacherRegisterView(generics.CreateAPIView):
    serializer_class = TeacherRegisterSerializer


class StudentRegisterView(generics.CreateAPIView):
    serializer_class = StudentRegisterSerializer


class CustomLoginView(generics.GenericAPIView):
    serializer_class = LoginSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data
        refresh = RefreshToken.for_user(user)
        return Response({
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'full_name': user.full_name,
                'role': user.role,
            },
            'access': str(refresh.access_token),
            'refresh': str(refresh)
        }, status=status.HTTP_200_OK)


class LogoutView(generics.GenericAPIView):
    serializer_class = LogoutSerializer
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({'detail': 'Р’С‹ РІС‹С€Р»Рё РёР· СЃРёСЃС‚РµРјС‹.'}, status=status.HTTP_205_RESET_CONTENT)


# ==================== USER PROFILE ====================

class UserProfileListAPIView(generics.ListAPIView):
    queryset = UserProfile.objects.order_by('id')
    serializer_class = UserProfileListSerializer
    permission_classes = [permissions.IsAuthenticated]


class UserProfileDetailAPIView(generics.RetrieveAPIView):
    queryset = UserProfile.objects.order_by('id')
    serializer_class = UserProfileDetailSerializer
    permission_classes = [permissions.IsAuthenticated]


# ==================== TEACHER ====================

class TeacherListAPIView(generics.ListAPIView):
    queryset = Teacher.objects.select_related('teacher').order_by('id')
    serializer_class = TeacherListSerializer
    permission_classes = [permissions.AllowAny]


class TeacherDetailAPIView(generics.RetrieveAPIView):
    queryset = Teacher.objects.select_related('teacher').order_by('id')
    serializer_class = TeacherDetailSerializer
    permission_classes = [permissions.AllowAny]


# ==================== STUDENT ====================

class StudentListAPIView(generics.ListAPIView):
    queryset = Student.objects.select_related('student').order_by('id')
    serializer_class = StudentListSerializer
    permission_classes = [permissions.IsAuthenticated]


class StudentDetailAPIView(generics.RetrieveAPIView):
    queryset = Student.objects.select_related('student').order_by('id')
    serializer_class = StudentDetailSerializer
    permission_classes = [permissions.IsAuthenticated]


# ==================== LINKS ====================

class LinksListAPIView(generics.ListAPIView):
    queryset = Links.objects.select_related('student__student').order_by('id')
    serializer_class = LinksListSerializer
    permission_classes = [permissions.IsAuthenticated]


class LinksDetailAPIView(generics.RetrieveAPIView):
    queryset = Links.objects.select_related('student__student').order_by('id')
    serializer_class = LinksDetailSerializer
    permission_classes = [permissions.IsAuthenticated]


# ==================== CATEGORY ====================

class CategoryListAPIView(generics.ListAPIView):
    queryset = Category.objects.order_by('id')
    serializer_class = CategoryListSerializer
    permission_classes = [permissions.AllowAny]


class CategoryDetailAPIView(generics.RetrieveAPIView):
    queryset = Category.objects.order_by('id')
    serializer_class = CategoryDetailSerializer
    permission_classes = [permissions.AllowAny]


# ==================== COURSE ====================

COURSE_SELECT_RELATED = ('category', 'created_by__teacher')


class CourseListAPIView(generics.ListAPIView):
    queryset = Course.objects.select_related(*COURSE_SELECT_RELATED).order_by('-created_at')
    serializer_class = CourseListSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = CourseFilter
    search_fields = ['course_name']
    ordering_fields = ['price']
    permission_classes = [permissions.AllowAny]


class CourseDetailAPIView(generics.RetrieveAPIView):
    queryset = Course.objects.select_related(*COURSE_SELECT_RELATED).order_by('-created_at')
    serializer_class = CourseDetailSerializer
    permission_classes = [permissions.AllowAny]


class CourseCreateAPIView(generics.CreateAPIView):
    queryset = Course.objects.all()
    serializer_class = CourseWriteSerializer
    permission_classes = [IsOwner]

    def perform_create(self, serializer):
        teacher = Teacher.objects.filter(teacher=self.request.user).first()
        if teacher is None:
            raise ValidationError({'detail': 'РџСЂРѕС„РёР»СЊ СѓС‡РёС‚РµР»СЏ РЅРµ РЅР°Р№РґРµРЅ.'})
        serializer.save(created_by=teacher)


class CourseUpdateAPIView(generics.UpdateAPIView):
    queryset = Course.objects.select_related(*COURSE_SELECT_RELATED).order_by('-created_at')
    serializer_class = CourseWriteSerializer
    permission_classes = [IsCourseOwner]


class CourseDeleteAPIView(generics.DestroyAPIView):
    queryset = Course.objects.all()
    serializer_class = CourseDetailSerializer
    permission_classes = [IsCourseOwner]


# ==================== LESSON ====================

LESSON_SELECT_RELATED = (
    'course__category', 'course__created_by__teacher',
)


class LessonListAPIView(generics.ListAPIView):
    queryset = Lesson.objects.select_related(*LESSON_SELECT_RELATED).order_by('id')
    serializer_class = LessonListSerializer
    permission_classes = [permissions.AllowAny]


class LessonDetailAPIView(generics.RetrieveAPIView):
    queryset = Lesson.objects.select_related(*LESSON_SELECT_RELATED).order_by('id')
    serializer_class = LessonDetailSerializer
    permission_classes = [permissions.AllowAny]


class LessonCreateAPIView(generics.CreateAPIView):
    queryset = Lesson.objects.all()
    serializer_class = LessonWriteSerializer
    permission_classes = [IsCourseContentOwner]


class LessonUpdateAPIView(generics.UpdateAPIView):
    queryset = Lesson.objects.all()
    serializer_class = LessonWriteSerializer
    permission_classes = [IsCourseContentOwner]


class LessonDeleteAPIView(generics.DestroyAPIView):
    queryset = Lesson.objects.all()
    serializer_class = LessonDetailSerializer
    permission_classes = [IsCourseContentOwner]


# ==================== ASSIGNMENT ====================

class AssignmentListAPIView(generics.ListAPIView):
    queryset = Assignment.objects.select_related(*LESSON_SELECT_RELATED).order_by('id')
    serializer_class = AssignmentListSerializer
    permission_classes = [permissions.AllowAny]


class AssignmentDetailAPIView(generics.RetrieveAPIView):
    queryset = Assignment.objects.select_related(*LESSON_SELECT_RELATED).prefetch_related('students__student').all()
    serializer_class = AssignmentDetailSerializer
    permission_classes = [permissions.AllowAny]


class AssignmentCreateAPIView(generics.CreateAPIView):
    queryset = Assignment.objects.all()
    serializer_class = AssignmentWriteSerializer
    permission_classes = [IsCourseContentOwner]


class AssignmentUpdateAPIView(generics.UpdateAPIView):
    queryset = Assignment.objects.all()
    serializer_class = AssignmentWriteSerializer
    permission_classes = [IsCourseContentOwner]


class AssignmentDeleteAPIView(generics.DestroyAPIView):
    queryset = Assignment.objects.all()
    serializer_class = AssignmentDetailSerializer
    permission_classes = [IsCourseContentOwner]


# ==================== EXAM ====================

class ExamListAPIView(generics.ListAPIView):
    queryset = Exam.objects.select_related(*LESSON_SELECT_RELATED).order_by('id')
    serializer_class = ExamListSerializer
    permission_classes = [permissions.AllowAny]


class ExamDetailAPIView(generics.RetrieveAPIView):
    queryset = Exam.objects.select_related(*LESSON_SELECT_RELATED).order_by('id')
    serializer_class = ExamDetailSerializer
    permission_classes = [permissions.AllowAny]


class ExamCreateAPIView(generics.CreateAPIView):
    queryset = Exam.objects.all()
    serializer_class = ExamWriteSerializer
    permission_classes = [IsCourseContentOwner]


class ExamUpdateAPIView(generics.UpdateAPIView):
    queryset = Exam.objects.all()
    serializer_class = ExamWriteSerializer
    permission_classes = [IsCourseContentOwner]


class ExamDeleteAPIView(generics.DestroyAPIView):
    queryset = Exam.objects.all()
    serializer_class = ExamDetailSerializer
    permission_classes = [IsCourseContentOwner]


# ==================== QUESTION ====================

QUESTION_SELECT_RELATED = ('exam__course__category', 'exam__course__created_by__teacher')
ANSWERS_SELECT_RELATED = ('questions__exam__course__category',
                          'questions__exam__course__created_by__teacher')


class QuestionListAPIView(generics.ListAPIView):
    queryset = Question.objects.select_related(*QUESTION_SELECT_RELATED).order_by('id')
    serializer_class = QuestionListSerializer
    permission_classes = [permissions.AllowAny]


class QuestionDetailAPIView(generics.RetrieveAPIView):
    queryset = Question.objects.select_related(*QUESTION_SELECT_RELATED).order_by('id')
    serializer_class = QuestionDetailSerializer
    permission_classes = [permissions.AllowAny]


class QuestionCreateAPIView(generics.CreateAPIView):
    queryset = Question.objects.all()
    serializer_class = QuestionWriteSerializer
    permission_classes = [IsCourseContentOwner]


class QuestionUpdateAPIView(generics.UpdateAPIView):
    queryset = Question.objects.all()
    serializer_class = QuestionWriteSerializer
    permission_classes = [IsCourseContentOwner]


class QuestionDeleteAPIView(generics.DestroyAPIView):
    queryset = Question.objects.all()
    serializer_class = QuestionDetailSerializer
    permission_classes = [IsCourseContentOwner]


# ==================== ANSWERS ====================

class AnswersListAPIView(generics.ListAPIView):
    queryset = Answers.objects.select_related(*ANSWERS_SELECT_RELATED).order_by('id')
    serializer_class = AnswersListSerializer
    permission_classes = [permissions.AllowAny]


class AnswersDetailAPIView(generics.RetrieveAPIView):
    queryset = Answers.objects.select_related(*ANSWERS_SELECT_RELATED).order_by('id')
    serializer_class = AnswersDetailSerializer
    permission_classes = [permissions.AllowAny]


class AnswersCreateAPIView(generics.CreateAPIView):
    queryset = Answers.objects.all()
    serializer_class = AnswersWriteSerializer
    permission_classes = [IsCourseContentOwner]


class AnswersUpdateAPIView(generics.UpdateAPIView):
    queryset = Answers.objects.all()
    serializer_class = AnswersWriteSerializer
    permission_classes = [IsCourseContentOwner]


class AnswersDeleteAPIView(generics.DestroyAPIView):
    queryset = Answers.objects.all()
    serializer_class = AnswersDetailSerializer
    permission_classes = [IsCourseContentOwner]


# ==================== CERTIFICATE ====================

class CertificateListAPIView(generics.ListAPIView):
    serializer_class = CertificateListSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        queryset = Certificate.objects.select_related(
            'student__student', 'course__category', 'course__created_by__teacher'
        )
        if self.request.user.is_staff:
            return queryset.order_by('-issued_at')
        return queryset.filter(student__student=self.request.user).order_by('-issued_at')


class CertificateDetailAPIView(generics.RetrieveAPIView):
    serializer_class = CertificateDetailSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        queryset = Certificate.objects.select_related(
            'student__student', 'course__category', 'course__created_by__teacher'
        )
        if self.request.user.is_staff:
            return queryset.order_by('-issued_at')
        return queryset.filter(student__student=self.request.user).order_by('-issued_at')


# ==================== COURSE REVIEW ====================

class CourseReviewListAPIView(generics.ListAPIView):
    queryset = CourseReview.objects.select_related(
        'user__student', 'course__category', 'course__created_by__teacher'
    ).order_by('-id')
    serializer_class = CourseReviewListSerializer
    permission_classes = [permissions.AllowAny]


class CourseReviewDetailAPIView(generics.RetrieveAPIView):
    queryset = CourseReview.objects.select_related(
        'user__student', 'course__category', 'course__created_by__teacher'
    ).order_by('-id')
    serializer_class = CourseReviewDetailSerializer
    permission_classes = [permissions.AllowAny]


class CourseReviewCreateAPIView(generics.CreateAPIView):
    queryset = CourseReview.objects.all()
    serializer_class = CourseReviewWriteSerializer
    permission_classes = [IsStudent]


class CourseReviewUpdateAPIView(generics.UpdateAPIView):
    queryset = CourseReview.objects.all()
    serializer_class = CourseReviewWriteSerializer
    permission_classes = [IsStudent, IsReviewOwner]


class CourseReviewDeleteAPIView(generics.DestroyAPIView):
    queryset = CourseReview.objects.all()
    serializer_class = CourseReviewDetailSerializer
    permission_classes = [IsStudent, IsReviewOwner]


# ==================== CART ====================

class CartListAPIView(generics.ListAPIView):
    serializer_class = CartListSerializer
    permission_classes = [IsStudent]

    def get_queryset(self):
        return Cart.objects.select_related('user').filter(user=self.request.user).order_by('id')


class CartDetailAPIView(generics.RetrieveAPIView):
    serializer_class = CartDetailSerializer
    permission_classes = [IsStudent]

    def get_queryset(self):
        return Cart.objects.select_related('user').filter(user=self.request.user).order_by('id')


class CartCreateAPIView(generics.CreateAPIView):
    queryset = Cart.objects.all()
    serializer_class = CartWriteSerializer
    permission_classes = [IsStudent]


# ==================== CART ITEM ====================

class CartItemListAPIView(generics.ListAPIView):
    serializer_class = CartItemListSerializer
    permission_classes = [IsStudent]

    def get_queryset(self):
        return CartItem.objects.select_related(
            'cart__user', 'course__category', 'course__created_by__teacher'
        ).filter(cart__user=self.request.user).order_by('id')


class CartItemDetailAPIView(generics.RetrieveAPIView):
    serializer_class = CartItemDetailSerializer
    permission_classes = [IsStudent]

    def get_queryset(self):
        return CartItem.objects.select_related(
            'cart__user', 'course__category', 'course__created_by__teacher'
        ).filter(cart__user=self.request.user).order_by('id')


class CartItemCreateAPIView(generics.CreateAPIView):
    queryset = CartItem.objects.all()
    serializer_class = CartItemWriteSerializer
    permission_classes = [IsStudent]

