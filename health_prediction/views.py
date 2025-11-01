from django.shortcuts import render
from django.views import View
from django.http import JsonResponse
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
import joblib
import os
from .models import HealthPrediction
import json
import pandas as pd


class PredictionView(APIView):
    """
    API endpoint for health risk prediction
    """
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.model = None
        self.scaler = None
        self.encoders = None
        self.target_encoder = None
        self.feature_columns = None
        self.load_models()

    def load_models(self):
        """Load pre-trained models"""
        try:
            base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            self.model = joblib.load(os.path.join(base_path, 'health_model.joblib'))
            self.scaler = joblib.load(os.path.join(base_path, 'scaler.joblib'))
            self.encoders = joblib.load(os.path.join(base_path, 'encoders.joblib'))
            self.target_encoder = joblib.load(os.path.join(base_path, 'target_encoder.joblib'))
            self.feature_columns = joblib.load(os.path.join(base_path, 'feature_columns.joblib'))
        except Exception as e:
            print(f"Error loading models: {e}")

    def get_recommendations(self, disease, user_data):
        """
        Generate personalized recommendations based on predicted disease
        """
        recommendations = {
            'stroke': [
                "Monitor blood pressure regularly (target: <140/90 mmHg)",
                "Reduce sodium intake to less than 2,300 mg/day",
                "Increase physical activity to at least 150 minutes/week",
                "Quit smoking immediately",
                "Manage stress through meditation or yoga",
                "Maintain a healthy weight (BMI 18.5-24.9)",
                "Limit alcohol consumption",
                "Eat more fruits and vegetables (aim for 5 portions/day)",
                "Take prescribed medications (aspirin, anticoagulants) as directed",
                "Regular health checkups every 3-6 months"
            ],
            'heart_disease': [
                "Monitor blood pressure and cholesterol levels regularly",
                "Reduce saturated fat intake (<7% of daily calories)",
                "Increase fiber intake to 25-30g/day",
                "Exercise moderately for 30 minutes, 5 days/week",
                "Maintain a healthy weight",
                "Quit smoking and avoid secondhand smoke",
                "Limit salt intake to <2,300 mg/day",
                "Manage stress and get adequate sleep (7-9 hours)",
                "Consider cardiac rehabilitation programs",
                "Regular ECG and stress tests as recommended"
            ],
            'diabetes': [
                "Monitor blood glucose levels regularly (fasting <126 mg/dL)",
                "Reduce refined sugar and refined carbohydrates",
                "Increase whole grains, lean proteins, and healthy fats",
                "Exercise regularly (150 min/week of moderate activity)",
                "Maintain healthy body weight (BMI 18.5-24.9)",
                "Drink plenty of water, limit sugary drinks",
                "Take prescribed medications consistently",
                "Get regular eye, foot, and kidney health checkups",
                "Manage stress and maintain emotional well-being",
                "Consult with a dietitian for personalized meal planning"
            ],
            'normal': [
                "Continue maintaining a healthy lifestyle",
                "Keep exercising 150 minutes per week",
                "Eat a balanced diet rich in fruits and vegetables",
                "Maintain a healthy BMI (18.5-24.9)",
                "Get 7-9 hours of quality sleep daily",
                "Manage stress through relaxation techniques",
                "Stay hydrated by drinking 8-10 glasses of water daily",
                "Avoid smoking and limit alcohol consumption",
                "Regular health checkups annually",
                "Stay socially connected and maintain mental health"
            ]
        }
        return recommendations.get(disease, [])

    def post(self, request):
        
        """
        Handle prediction requests
        
        """
        
        def post(self, request):
            data = request.data
            # Prepare input dict from data (numeric + categorical)
            # Encode and scale features as per earlier snippet
            # Predict using model
            disease = self.target_encoder.inverse_transform([prediction])[0]
            probability = max(self.model.predict_proba(...)[0]) * 100

            return Response({
                'status': 'success',
                'disease': disease,
                'probability': round(probability, 2),
                'recommendations': self.get_recommendations(disease, data)
            })

        try:
            print("RAW BODY:", request.body)
            print("CONTENT TYPE:", request.content_type)
            if request.content_type == 'application/json':
                data = json.loads(request.body)
                print("Loaded JSON data:", data)
            else:
                data = request.POST
                print("Loaded POST data:", data)
            if data is None or not hasattr(data, 'keys'):
                return Response({'status': 'error', 'message': 'No input data received.'}, status=400)

            # ...rest of code...
        except Exception as e:
            print("Exception in post():", str(e))
            return Response({'status': 'error', 'message': str(e)}, status=400)
        try:
    
            
            if request.content_type == 'application/json':
                data = json.loads(request.body)
            else:
                data = request.POST  # fallback for form submit
            if data is None or not hasattr(data, 'keys'):
                return Response({'status': 'error', 'message': 'No input data received.'}, status=400)
        # ...rest of code...

            # Map frontend field names to model training field names
            rename_map = {
                'diet_plan': 'Diet_Plan',
                'stress_level': 'Stress_Level',
                'physical_activity': 'Physical_Activity',
                'smoking_status': 'smoking_status',  # no change; for clarity
                'gender': 'gender'
            }

            # Prepare single-row dataframe for prediction
            input_data = {}
            # Numeric values
            input_data['age'] = int(data.get('age', 0))
            input_data['bmi'] = float(data.get('bmi', 0))
            input_data['systolic_bp'] = int(data.get('systolic_bp', 0))
            input_data['diastolic_bp'] = int(data.get('diastolic_bp', 0))
            input_data['avg_glucose_level'] = float(data.get('avg_glucose_level', 0))
            input_data['Cholesterol_mg_dL'] = int(data.get('cholesterol', 0))
            input_data['hypertension'] = int(data.get('hypertension', 0))
            input_data['heart_disease'] = int(data.get('heart_disease', 0))

            # Categorical values, normalized
            for key, model_field in rename_map.items():
                if key in data:
                    input_data[model_field] = data.get(key)

            # Create DataFrame
            df = pd.DataFrame([input_data])

            # Encode required columns
            for col in self.encoders.keys():
                if col in df:
                    try:
                        df[col] = self.encoders[col].transform(df[col].astype(str))
                    except Exception as e:
                        allowed = list(self.encoders[col].classes_)
                        val = list(df[col])
                        return Response({
                            'status': 'error',
                            'message': f"Invalid value for '{col}'. Allowed: {allowed}. Got: {val}"
                        }, status=status.HTTP_400_BAD_REQUEST)
                else:
                    df[col] = 0  # default/fallback value if missing

            # Arrange DataFrame columns in proper model order
            missing_cols = [col for col in self.feature_columns if col not in df.columns]
            for col in missing_cols:
                df[col] = 0  # fill missing columns with zeros

            X = df[self.feature_columns]

            # Scale features
            input_scaled = self.scaler.transform(X)

            # Make prediction
            prediction = self.model.predict(input_scaled)
            probabilities = self.model.predict_proba(input_scaled)[0]

            # Decode predicted disease if target_encoder exists
            if hasattr(self.target_encoder, "inverse_transform"):
                disease = self.target_encoder.inverse_transform([prediction[0]])[0]
            else:
                disease = str(prediction[0])

            probability = float(max(probabilities) * 100)
            recommendations = self.get_recommendations(disease, data)

            # Save to database
            health_pred = HealthPrediction.objects.create(
            age=int(data.get('age', 0)),
            gender=data.get('gender', 'Male'),
            bmi=float(data.get('bmi', 0)),
            systolic_bp=int(data.get('systolic_bp', 0)),
            diastolic_bp=int(data.get('diastolic_bp', 0)),
            avg_glucose_level=float(data.get('avg_glucose_level', 0)),
            cholesterol=int(data.get('cholesterol', 0)),
            smoking_status=data.get('smoking_status', ''),
            hypertension=bool(data.get('hypertension', False)),
            heart_disease=bool(data.get('heart_disease', False)),
            physical_activity=data.get('physical_activity', ''),
            diet_plan=data.get('diet_plan', ''),
            stress_level=data.get('stress_level', ''),
            disease=disease,  # save model predicted disease here
            disease_probability=probability,
            recommendations=json.dumps(recommendations))


            

            return Response({
                'status': 'success',
                'disease': disease,
                'probability': round(probability, 2),
                'recommendations': recommendations,
                'prediction_id': health_pred.id
            }, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({
                'status': 'error',
                'message': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)

class PredictionHistoryView(APIView):
    """
    Get user's prediction history
    """
    def get(self, request):
        predictions = HealthPrediction.objects.all().order_by('-created_at')[:10]
        data = []
        for pred in predictions:
            data.append({
                'id': pred.id,
                'age': pred.age,
                'gender': pred.gender,
                'disease': pred.predicted_disease,
                'probability': pred.disease_probability,
                'created_at': pred.created_at.strftime('%Y-%m-%d %H:%M:%S')
            })
        return Response(data, status=status.HTTP_200_OK)

def dashboard(request):
    """
    Render dashboard template
    """
    return render(request, 'dashboard.html')
