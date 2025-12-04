import React from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '@/App';
import { Button } from '@/components/ui/button';
import { Plus, BookOpen, TrendingUp, Users } from 'lucide-react';

const HomePage = () => {
  const navigate = useNavigate();
  const { isAuthenticated } = useAuth();

  return (
    <div className="min-h-[calc(100vh-64px)] bg-gradient-to-br from-coral-50 via-peach-50 to-white">
      {/* Hero Section */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-20 pb-16">
        <div className="text-center">
          <h1 className="text-5xl sm:text-6xl lg:text-7xl font-bold text-gray-900 mb-6">
            Create & Share
            <br />
            <span className="bg-gradient-to-r from-coral-500 to-peach-500 bg-clip-text text-transparent">
              Amazing Quizzes
            </span>
          </h1>
          <p className="text-lg sm:text-xl text-gray-600 mb-12 max-w-2xl mx-auto">
            Build interactive quizzes in minutes. Test knowledge, engage your audience, and track results effortlessly.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            {isAuthenticated ? (
              <>
                <Button
                  size="lg"
                  onClick={() => navigate('/create-quiz')}
                  className="bg-gradient-to-r from-coral-500 to-peach-500 text-white hover:from-coral-600 hover:to-peach-600 text-lg px-8 py-6 rounded-full"
                  data-testid="home-create-quiz-btn"
                >
                  <Plus className="w-5 h-5 mr-2" />
                  Create Quiz
                </Button>
                <Button
                  size="lg"
                  variant="outline"
                  onClick={() => navigate('/quizzes')}
                  className="border-2 border-coral-500 text-coral-500 hover:bg-coral-50 text-lg px-8 py-6 rounded-full"
                  data-testid="home-browse-quizzes-btn"
                >
                  <BookOpen className="w-5 h-5 mr-2" />
                  Browse Quizzes
                </Button>
              </>
            ) : (
              <>
                <Button
                  size="lg"
                  onClick={() => navigate('/register')}
                  className="bg-gradient-to-r from-coral-500 to-peach-500 text-white hover:from-coral-600 hover:to-peach-600 text-lg px-8 py-6 rounded-full"
                  data-testid="home-get-started-btn"
                >
                  Get Started
                </Button>
                <Button
                  size="lg"
                  variant="outline"
                  onClick={() => navigate('/quizzes')}
                  className="border-2 border-coral-500 text-coral-500 hover:bg-coral-50 text-lg px-8 py-6 rounded-full"
                  data-testid="home-browse-quizzes-guest-btn"
                >
                  <BookOpen className="w-5 h-5 mr-2" />
                  Browse Quizzes
                </Button>
              </>
            )}
          </div>
        </div>
      </div>

      {/* Features Section */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          <div className="bg-white rounded-2xl p-8 shadow-sm hover:shadow-md transition-shadow" data-testid="feature-card-1">
            <div className="w-14 h-14 bg-gradient-to-br from-coral-400 to-peach-400 rounded-xl flex items-center justify-center mb-6">
              <Plus className="w-7 h-7 text-white" />
            </div>
            <h3 className="text-xl font-semibold text-gray-900 mb-3">Easy to Create</h3>
            <p className="text-gray-600">
              Build quizzes in minutes with our intuitive interface. Add questions, options, and correct answers effortlessly.
            </p>
          </div>

          <div className="bg-white rounded-2xl p-8 shadow-sm hover:shadow-md transition-shadow" data-testid="feature-card-2">
            <div className="w-14 h-14 bg-gradient-to-br from-coral-400 to-peach-400 rounded-xl flex items-center justify-center mb-6">
              <Users className="w-7 h-7 text-white" />
            </div>
            <h3 className="text-xl font-semibold text-gray-900 mb-3">Share & Engage</h3>
            <p className="text-gray-600">
              Share your quizzes with anyone. Perfect for education, training, or just for fun with friends.
            </p>
          </div>

          <div className="bg-white rounded-2xl p-8 shadow-sm hover:shadow-md transition-shadow" data-testid="feature-card-3">
            <div className="w-14 h-14 bg-gradient-to-br from-coral-400 to-peach-400 rounded-xl flex items-center justify-center mb-6">
              <TrendingUp className="w-7 h-7 text-white" />
            </div>
            <h3 className="text-xl font-semibold text-gray-900 mb-3">Track Results</h3>
            <p className="text-gray-600">
              See how participants perform. Get instant scores and detailed results for every quiz attempt.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default HomePage;
