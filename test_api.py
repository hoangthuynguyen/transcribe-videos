#!/usr/bin/env python3
"""
Test script for Video Transcription Service
Run this to test the API endpoints locally
"""

import requests
import time
import os
from pathlib import Path

# Configuration
BASE_URL = "http://localhost:8000"
TEST_VIDEO_PATH = "test_video.mp4"  # Replace with actual test video

def test_health():
    """Test if the service is running"""
    try:
        response = requests.get(f"{BASE_URL}/")
        print(f"✅ Service is running: {response.status_code}")
        return True
    except requests.exceptions.ConnectionError:
        print("❌ Service is not running. Please start it with: python main.py")
        return False

def test_upload():
    """Test video upload"""
    if not os.path.exists(TEST_VIDEO_PATH):
        print(f"❌ Test video not found: {TEST_VIDEO_PATH}")
        print("Please place a test video file in the project directory")
        return False
    
    try:
        with open(TEST_VIDEO_PATH, 'rb') as f:
            files = {'files': (TEST_VIDEO_PATH, f, 'video/mp4')}
            data = {'model_size': 'base'}
            
            response = requests.post(f"{BASE_URL}/upload", files=files, data=data)
            
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Upload successful: {result}")
            return result.get('task_ids', [])
        else:
            print(f"❌ Upload failed: {response.status_code} - {response.text}")
            return []
    except Exception as e:
        print(f"❌ Upload error: {e}")
        return []

def test_status(task_ids):
    """Test status checking"""
    if not task_ids:
        print("❌ No task IDs to check")
        return
    
    for task_id in task_ids:
        try:
            response = requests.get(f"{BASE_URL}/status/{task_id}")
            if response.status_code == 200:
                status = response.json()
                print(f"✅ Task {task_id}: {status['status']} - {status['progress']}%")
            else:
                print(f"❌ Status check failed: {response.status_code}")
        except Exception as e:
            print(f"❌ Status check error: {e}")

def test_download(filename):
    """Test file download"""
    try:
        response = requests.get(f"{BASE_URL}/download/{filename}")
        if response.status_code == 200:
            print(f"✅ Download successful: {filename}")
            # Save the file
            with open(f"downloaded_{filename}", 'wb') as f:
                f.write(response.content)
            print(f"✅ File saved as: downloaded_{filename}")
        else:
            print(f"❌ Download failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Download error: {e}")

def main():
    """Run all tests"""
    print("🧪 Testing Video Transcription Service")
    print("=" * 50)
    
    # Test 1: Health check
    print("\n1. Testing service health...")
    if not test_health():
        return
    
    # Test 2: Upload
    print("\n2. Testing video upload...")
    task_ids = test_upload()
    
    if task_ids:
        # Test 3: Status monitoring
        print("\n3. Monitoring transcription progress...")
        for i in range(10):  # Check status 10 times
            test_status(task_ids)
            time.sleep(5)  # Wait 5 seconds between checks
            
            # Check if any task is completed
            completed = False
            for task_id in task_ids:
                try:
                    response = requests.get(f"{BASE_URL}/status/{task_id}")
                    if response.status_code == 200:
                        status = response.json()
                        if status['status'] == 'completed':
                            completed = True
                            # Test 4: Download
                            print(f"\n4. Testing download for task {task_id}...")
                            if status.get('result_files'):
                                test_download(status['result_files'][0])
                            break
                except:
                    pass
            
            if completed:
                break
        
        # Test 5: Get all tasks
        print("\n5. Testing get all tasks...")
        try:
            response = requests.get(f"{BASE_URL}/tasks")
            if response.status_code == 200:
                tasks = response.json()
                print(f"✅ Found {len(tasks)} tasks")
            else:
                print(f"❌ Get tasks failed: {response.status_code}")
        except Exception as e:
            print(f"❌ Get tasks error: {e}")
    
    print("\n" + "=" * 50)
    print("🏁 Testing completed!")

if __name__ == "__main__":
    main()
