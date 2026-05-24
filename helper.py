from ultralytics import YOLO
import time
import streamlit as st
import cv2
import settings
import threading
from datetime import datetime


def sleep_and_clear_success():
    time.sleep(3)
    if 'recyclable_placeholder' in st.session_state:
        st.session_state['recyclable_placeholder'].empty()
    if 'non_recyclable_placeholder' in st.session_state:
        st.session_state['non_recyclable_placeholder'].empty()
    if 'hazardous_placeholder' in st.session_state:
        st.session_state['hazardous_placeholder'].empty()


def load_model(model_path):
    return YOLO(model_path)


def classify_waste_type(detected_items):
    recyclable_items     = set(detected_items) & set(settings.RECYCLABLE)
    non_recyclable_items = set(detected_items) & set(settings.NON_RECYCLABLE)
    hazardous_items      = set(detected_items) & set(settings.HAZARDOUS)
    return recyclable_items, non_recyclable_items, hazardous_items


def remove_dash_from_class_name(class_name):
    return class_name.replace("_", " ")


def _save_to_history(recyclable_items, non_recyclable_items, hazardous_items):
    """Save newly detected items to permanent session history — skip duplicates."""
    if 'detection_history' not in st.session_state:
        st.session_state['detection_history'] = []

    timestamp = datetime.now().strftime("%H:%M:%S")
    existing  = [e['item'] for e in st.session_state['detection_history']]

    for item in recyclable_items:
        name = remove_dash_from_class_name(item)
        if name not in existing:
            st.session_state['detection_history'].append(
                {'item': name, 'category': 'Recyclable', 'time': timestamp}
            )
            existing.append(name)

    for item in non_recyclable_items:
        name = remove_dash_from_class_name(item)
        if name not in existing:
            st.session_state['detection_history'].append(
                {'item': name, 'category': 'Non-Recyclable', 'time': timestamp}
            )
            existing.append(name)

    for item in hazardous_items:
        name = remove_dash_from_class_name(item)
        if name not in existing:
            st.session_state['detection_history'].append(
                {'item': name, 'category': 'Hazardous', 'time': timestamp}
            )
            existing.append(name)


def _display_detected_frames(model, st_frame, image):
    image = cv2.resize(image, (640, int(640 * (9 / 16))))

    if 'unique_classes' not in st.session_state:
        st.session_state['unique_classes'] = set()
    if 'recyclable_placeholder' not in st.session_state:
        st.session_state['recyclable_placeholder'] = st.sidebar.empty()
    if 'non_recyclable_placeholder' not in st.session_state:
        st.session_state['non_recyclable_placeholder'] = st.sidebar.empty()
    if 'hazardous_placeholder' not in st.session_state:
        st.session_state['hazardous_placeholder'] = st.sidebar.empty()
    if 'last_detection_time' not in st.session_state:
        st.session_state['last_detection_time'] = 0

    res   = model.predict(image, conf=0.6)
    names = model.names

    for result in res:
        # Filter out person class
        new_classes = set([
            names[int(c)] for c in result.boxes.cls
            if names[int(c)].lower() != 'person'
        ])

        if new_classes != st.session_state['unique_classes']:
            st.session_state['unique_classes'] = new_classes
            st.session_state['recyclable_placeholder'].markdown('')
            st.session_state['non_recyclable_placeholder'].markdown('')
            st.session_state['hazardous_placeholder'].markdown('')

            detected_items = set(new_classes)
            recyclable_items, non_recyclable_items, hazardous_items = classify_waste_type(detected_items)

            if recyclable_items:
                items_str = "\n- ".join(remove_dash_from_class_name(i) for i in recyclable_items)
                st.session_state['recyclable_placeholder'].markdown(
                    f"<div class='stRecyclable'>Recyclable items:\n\n- {items_str}</div>",
                    unsafe_allow_html=True,
                )
            if non_recyclable_items:
                items_str = "\n- ".join(remove_dash_from_class_name(i) for i in non_recyclable_items)
                st.session_state['non_recyclable_placeholder'].markdown(
                    f"<div class='stNonRecyclable'>Non-Recyclable items:\n\n- {items_str}</div>",
                    unsafe_allow_html=True,
                )
            if hazardous_items:
                items_str = "\n- ".join(remove_dash_from_class_name(i) for i in hazardous_items)
                st.session_state['hazardous_placeholder'].markdown(
                    f"<div class='stHazardous'>Hazardous items:\n\n- {items_str}</div>",
                    unsafe_allow_html=True,
                )

            # Save to permanent history
            _save_to_history(recyclable_items, non_recyclable_items, hazardous_items)

            threading.Thread(target=sleep_and_clear_success, daemon=True).start()
            st.session_state['last_detection_time'] = time.time()

    # Plot without person bounding boxes
    filtered_boxes = [
        b for b in res[0].boxes
        if res[0].names[int(b.cls[0])].lower() != 'person'
    ] if res[0].boxes else []
    res[0].boxes = filtered_boxes
    res_plotted = res[0].plot()
    st_frame.image(res_plotted, channels="BGR")


def play_webcam(model):
    source_webcam = settings.WEBCAM_PATH

    # Initialize webcam running state
    if 'webcam_running' not in st.session_state:
        st.session_state['webcam_running'] = False

    # Start / Stop buttons side by side
    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button('▶ Start Detection', use_container_width=True):
            st.session_state['webcam_running'] = True
            st.session_state['unique_classes'] = set()  # reset on new session
    with col2:
        if st.button('⏹ Stop Camera', use_container_width=True):
            st.session_state['webcam_running'] = False

    # Run webcam loop only when active
    if st.session_state['webcam_running']:
        try:
            vid_cap = cv2.VideoCapture(source_webcam)
            if not vid_cap.isOpened():
                st.error("Camera not found. Check WEBCAM_PATH in settings.")
                st.session_state['webcam_running'] = False
                return

            st_frame = st.empty()
            while vid_cap.isOpened() and st.session_state.get('webcam_running', False):
                success, image = vid_cap.read()
                if success:
                    _display_detected_frames(model, st_frame, image)
                else:
                    break

            vid_cap.release()
        except Exception as e:
            st.sidebar.error("Error loading video: " + str(e))
            st.session_state['webcam_running'] = False

        # Rerun so graphs refresh with latest history
        st.rerun()