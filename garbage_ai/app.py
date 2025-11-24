import tensorflow as tf
from tensorflow.keras.layers import DepthwiseConv2D, Activation, ReLU
import numpy as np
import streamlit as st 
from PIL import Image
import os 

# --- 💡 DepthwiseConv2D 오류 우회를 위한 커스텀 클래스 정의 (최상위 레벨) ---
# 이전 오류인 'groups' 인자 문제를 우회하기 위해 정의합니다.
class CustomDepthwiseConv2D(DepthwiseConv2D):
    """groups=1 인자를 처리할 수 있도록 DepthwiseConv2D를 확장하여 groups 인자 제거"""
    def __init__(self, **kwargs):
        if 'groups' in kwargs:
            kwargs.pop('groups') # 오류를 발생시키는 groups 인자를 제거합니다.
        super().__init__(**kwargs)          
# --------------------------------------------------------------------------

# --- 1. 경로 설정 및 상수 정의 ---
# 수정 후: 백슬래시(\)를 모두 슬래시(/)로 변경합니다.
MODEL_PATH = "C:/Users/user/Desktop/garbage_ai/model/keras_model.h5"
LABEL_PATH = "C:/Users/user/Desktop/garbage_ai/model/labels.txt"
TARGET_SIZE = (224, 224) 

# Keras 3 호환성 및 오류 우회를 위한 Custom Objects 정의
custom_objects = {
    'DepthwiseConv2D': CustomDepthwiseConv2D, # 커스텀 클래스를 매핑
    'relu': Activation('relu'), 
    'ReLU': ReLU,
    'tf': tf
}

# --- 2. 모델 및 레이블 로드 함수 ---
@st.cache_resource
def load_ml_resources():
    """모델과 레이블을 로드하여 반환합니다."""
    model = None
    labels = []

    # 모델 로드
    if os.path.exists(MODEL_PATH):
        try:
            model = tf.keras.models.load_model(
                MODEL_PATH,
                custom_objects=custom_objects, 
                compile=False 
            )
            print("✅ 모델 로드 성공.")
        except Exception as e:
            st.error(f"❌ 모델 로드 오류: {MODEL_PATH} 파일을 확인해 주세요. 오류: {e}")
            st.error("💡 모델 구조 자체의 호환성 문제(Sequential.call() 오류)일 가능성이 높습니다. Keras 버전을 확인하거나, 모델을 재저장해야 할 수 있습니다.")
            model = None 
    else:
        st.error(f"❌ 모델 파일이 지정된 경로에 없습니다: {MODEL_PATH}")

    # 레이블 로드
    if os.path.exists(LABEL_PATH):
        try:
            with open(LABEL_PATH, 'r', encoding='utf-8') as f:
                # 0. 레이블명, 1. 레이블명 ... 형식으로 저장된 파일을 로드
                labels = [line.strip().split(' ', 1)[-1] for line in f.readlines()]
            print("✅ 레이블 로드 성공.")
        except Exception as e:
            st.error(f"❌ 레이블 파일 로드 오류: {LABEL_PATH} 파일을 확인해 주세요. 오류: {e}")
    else:
        st.error(f"❌ 레이블 파일이 지정된 경로에 없습니다: {LABEL_PATH}")

    return model, labels

# --- 3. 이미지 전처리 함수 ---
def preprocess_image(image, target_size):
    """모델 입력에 맞게 이미지를 전처리 (크기 조정 및 정규화)"""
    image = image.convert('RGB')
    image = image.resize(target_size)
    image_array = np.asarray(image, dtype=np.float32)
    # 정규화: 0-255 -> -1.0 ~ 1.0
    normalized_image_array = (image_array / 127.5) - 1
    # 배치 차원 추가: (1, H, W, 3)
    data = np.expand_dims(normalized_image_array, axis=0)
    return data

# --- 4. Streamlit 앱 실행 함수 ---
def main():
    """Streamlit 애플리케이션의 메인 함수"""
    
    st.title("🌱 이미지 분류 웹 서비스")
    st.header("Keras 모델을 사용한 이미지 분류 데모")
    
    model, LABELS = load_ml_resources()

    if model is None or not LABELS:
        st.warning("모델 또는 레이블이 로드되지 않아 예측을 수행할 수 없습니다. 파일을 확인해 주세요.")
        return # 로드 실패 시 함수 종료

    # 파일 업로드 위젯
    uploaded_file = st.file_uploader(
        "분류하고 싶은 이미지를 업로드하세요...", 
        type=["jpg", "jpeg", "png"]
    )

    if uploaded_file is not None and model is not None:
        image = Image.open(uploaded_file)
        st.image(image, caption='업로드된 이미지.', use_column_width=True)
        st.write("")
        st.write("분류 중...")

        # 모델의 입력 크기 확인
        try:
            input_target_size = model.input_shape[1:3] 
        except:
            input_target_size = TARGET_SIZE 
            
        processed_data = preprocess_image(image, target_size=input_target_size)
        
        if processed_data is not None:
            # 모델 예측 실행
            try:
                prediction = model.predict(processed_data, verbose=0)
                predicted_index = np.argmax(prediction)
                predicted_label = LABELS[predicted_index]
                confidence_score = prediction[0][predicted_index]
                
                # 결과 표시
                st.success(f"✅ 예측 완료!")
                st.subheader(f"결과: **{predicted_label}**")
                st.write(f"정확도 (Confidence): **{confidence_score * 100:.2f}%**")
                
                # 상위 예측 결과 표시
                st.markdown("---")
                st.subheader("📊 상위 예측 결과")
                
                top_indices = np.argsort(prediction[0])[::-1]
                num_results = min(3, len(LABELS)) 

                for i in top_indices[:num_results]:
                    label = LABELS[i]
                    score = prediction[0][i]
                    st.text(f"- {label}: {score * 100:.2f}%")
                    
            except Exception as e:
                st.error(f"❌ 예측 중 오류 발생. 오류: {e}")

# --- 파일 실행 ---
if __name__ == "__main__":
    main()