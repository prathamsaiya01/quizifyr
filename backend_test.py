import requests
import sys
import json
from datetime import datetime

class QuizMakerAPITester:
    def __init__(self, base_url="https://quizify-39.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.token = None
        self.user_id = None
        self.tests_run = 0
        self.tests_passed = 0
        self.created_quiz_id = None

    def run_test(self, name, method, endpoint, expected_status, data=None, auth_required=False):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}
        if auth_required and self.token:
            headers['Authorization'] = f'Bearer {self.token}'

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=30)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=30)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers, timeout=30)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, timeout=30)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    print(f"   Response: {json.dumps(response_data, indent=2)[:200]}...")
                    return True, response_data
                except:
                    return True, {}
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"   Error: {error_data}")
                except:
                    print(f"   Error: {response.text}")
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_user_registration(self):
        """Test user registration"""
        timestamp = datetime.now().strftime('%H%M%S')
        user_data = {
            "name": f"Test User {timestamp}",
            "email": f"test{timestamp}@example.com",
            "password": "TestPass123!"
        }
        
        success, response = self.run_test(
            "User Registration",
            "POST",
            "auth/register",
            200,
            data=user_data
        )
        
        if success and 'access_token' in response:
            self.token = response['access_token']
            self.user_id = response['user']['id']
            print(f"   Token obtained: {self.token[:20]}...")
            return True
        return False

    def test_user_login(self):
        """Test user login with existing credentials"""
        # First register a user
        timestamp = datetime.now().strftime('%H%M%S')
        user_data = {
            "name": f"Login Test User {timestamp}",
            "email": f"logintest{timestamp}@example.com",
            "password": "TestPass123!"
        }
        
        # Register first
        reg_success, reg_response = self.run_test(
            "Registration for Login Test",
            "POST",
            "auth/register",
            200,
            data=user_data
        )
        
        if not reg_success:
            return False
            
        # Now test login
        login_data = {
            "email": user_data["email"],
            "password": user_data["password"]
        }
        
        success, response = self.run_test(
            "User Login",
            "POST",
            "auth/login",
            200,
            data=login_data
        )
        
        return success and 'access_token' in response

    def test_get_current_user(self):
        """Test getting current user info"""
        success, response = self.run_test(
            "Get Current User",
            "GET",
            "auth/me",
            200,
            auth_required=True
        )
        return success

    def test_create_quiz(self):
        """Test creating a new quiz"""
        quiz_data = {
            "title": "Test Quiz - API Testing",
            "description": "A test quiz created during API testing",
            "questions": [
                {
                    "question_text": "What is 2 + 2?",
                    "options": ["3", "4", "5", "6"],
                    "correct_index": 1
                },
                {
                    "question_text": "What is the capital of France?",
                    "options": ["London", "Berlin", "Paris", "Madrid"],
                    "correct_index": 2
                }
            ]
        }
        
        success, response = self.run_test(
            "Create Quiz",
            "POST",
            "quizzes",
            200,
            data=quiz_data,
            auth_required=True
        )
        
        if success and 'id' in response:
            self.created_quiz_id = response['id']
            print(f"   Created quiz ID: {self.created_quiz_id}")
            return True
        return False

    def test_get_quizzes(self):
        """Test getting all quizzes"""
        success, response = self.run_test(
            "Get All Quizzes",
            "GET",
            "quizzes",
            200
        )
        
        if success:
            print(f"   Found {len(response)} quizzes")
        return success

    def test_get_quiz_by_id(self):
        """Test getting a specific quiz by ID"""
        if not self.created_quiz_id:
            print("❌ No quiz ID available for testing")
            return False
            
        success, response = self.run_test(
            "Get Quiz by ID",
            "GET",
            f"quizzes/{self.created_quiz_id}",
            200
        )
        return success

    def test_submit_quiz_result(self):
        """Test submitting quiz answers"""
        if not self.created_quiz_id:
            print("❌ No quiz ID available for testing")
            return False
            
        result_data = {
            "quiz_id": self.created_quiz_id,
            "answers": [
                {"question_index": 0, "selected_index": 1},  # Correct answer
                {"question_index": 1, "selected_index": 0}   # Wrong answer
            ]
        }
        
        success, response = self.run_test(
            "Submit Quiz Result",
            "POST",
            "results/submit",
            200,
            data=result_data,
            auth_required=True
        )
        
        if success:
            print(f"   Score: {response.get('score', 'N/A')}/{response.get('total', 'N/A')}")
        return success

    def test_get_user_results(self):
        """Test getting user's results"""
        if not self.user_id:
            print("❌ No user ID available for testing")
            return False
            
        success, response = self.run_test(
            "Get User Results",
            "GET",
            f"results/user/{self.user_id}",
            200,
            auth_required=True
        )
        
        if success:
            print(f"   Found {len(response)} results for user")
        return success

    def test_delete_quiz(self):
        """Test deleting a quiz"""
        if not self.created_quiz_id:
            print("❌ No quiz ID available for testing")
            return False
            
        success, response = self.run_test(
            "Delete Quiz",
            "DELETE",
            f"quizzes/{self.created_quiz_id}",
            200,
            auth_required=True
        )
        return success

    def test_invalid_endpoints(self):
        """Test error handling for invalid endpoints"""
        # Test 404 for non-existent quiz
        success, _ = self.run_test(
            "Get Non-existent Quiz (404 Test)",
            "GET",
            "quizzes/non-existent-id",
            404
        )
        
        # Test unauthorized access
        old_token = self.token
        self.token = None
        success2, _ = self.run_test(
            "Unauthorized Access Test",
            "GET",
            "auth/me",
            401
        )
        self.token = old_token
        
        return success and success2

def main():
    print("🚀 Starting Quiz Maker API Tests")
    print("=" * 50)
    
    tester = QuizMakerAPITester()
    
    # Test sequence
    tests = [
        ("User Registration", tester.test_user_registration),
        ("User Login", tester.test_user_login),
        ("Get Current User", tester.test_get_current_user),
        ("Create Quiz", tester.test_create_quiz),
        ("Get All Quizzes", tester.test_get_quizzes),
        ("Get Quiz by ID", tester.test_get_quiz_by_id),
        ("Submit Quiz Result", tester.test_submit_quiz_result),
        ("Get User Results", tester.test_get_user_results),
        ("Delete Quiz", tester.test_delete_quiz),
        ("Error Handling", tester.test_invalid_endpoints)
    ]
    
    failed_tests = []
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        try:
            if not test_func():
                failed_tests.append(test_name)
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {str(e)}")
            failed_tests.append(test_name)
    
    # Print final results
    print(f"\n{'='*50}")
    print(f"📊 FINAL RESULTS")
    print(f"{'='*50}")
    print(f"Tests passed: {tester.tests_passed}/{tester.tests_run}")
    print(f"Success rate: {(tester.tests_passed/tester.tests_run)*100:.1f}%")
    
    if failed_tests:
        print(f"\n❌ Failed tests:")
        for test in failed_tests:
            print(f"   - {test}")
    else:
        print(f"\n✅ All tests passed!")
    
    return 0 if len(failed_tests) == 0 else 1

if __name__ == "__main__":
    sys.exit(main())