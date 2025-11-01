from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator

class HealthPrediction(models.Model):
    DISEASE_CHOICES = [
        ('normal', 'Normal'),
        ('diabetes', 'Diabetes'),
        ('heart_disease', 'Heart Disease'),
        ('stroke', 'Stroke'),
    ]
    
    # Demographics
    age = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(120)])
    gender = models.CharField(max_length=20, choices=[('Male', 'Male'), ('Female', 'Female')])
    
    # Biometric Data
    bmi = models.FloatField(validators=[MinValueValidator(10), MaxValueValidator(60)])
    systolic_bp = models.IntegerField(validators=[MinValueValidator(60), MaxValueValidator(200)])
    diastolic_bp = models.IntegerField(validators=[MinValueValidator(40), MaxValueValidator(130)])
    avg_glucose_level = models.FloatField(validators=[MinValueValidator(40), MaxValueValidator(300)])
    cholesterol = models.IntegerField(validators=[MinValueValidator(100), MaxValueValidator(400)])
    disease = models.CharField(max_length=50, blank=True, null=True)
    recommendations = models.JSONField(null=True, blank=True)
    
    # Lifestyle Factors
    smoking_status = models.CharField(max_length=50, blank=True)
    physical_activity = models.CharField(max_length=50, blank=True)
    diet_plan = models.CharField(max_length=50, blank=True)
    stress_level = models.CharField(max_length=20, blank=True)
    
    # Medical History
    hypertension = models.BooleanField(default=False)
    heart_disease = models.BooleanField(default=False)
    
    # Prediction Results
    predicted_disease = models.CharField(max_length=50, choices=DISEASE_CHOICES, blank=True)
    disease_probability = models.FloatField(default=0.0, validators=[MinValueValidator(0), MaxValueValidator(100)])
    recommendations = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = "Health Predictions"
    
    def __str__(self):
        return f"Prediction for {self.gender} ({self.age}yrs) - {self.predicted_disease}"
