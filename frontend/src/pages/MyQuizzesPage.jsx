import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '@/App';
import axios from 'axios';
import { API } from '@/App';
import { Button } from '@/components/ui/button';
import { toast } from 'sonner';
import { Play, Trash2, BookOpen, Clock } from 'lucide-react';

const MyQuizzesPage = () => {
  const navigate = useNavigate();
  const { user } = useAuth();
  const [quizzes, setQuizzes] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchMyQuizzes();
  }, []);

  const fetchMyQuizzes = async () => {
    try {
      const response = await axios.get(`${API}/quizzes`);
      const myQuizzes = response.data.filter(q => q.created_by_name === user.name);
      setQuizzes(myQuizzes);
    } catch (error) {
      toast.error('Failed to load your quizzes');
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (quizId) => {
    if (!window.confirm('Are you sure you want to delete this quiz?')) {
      return;
    }

    try {
      await axios.delete(`${API}/quizzes/${quizId}`);
      toast.success('Quiz deleted successfully');
      setQuizzes(quizzes.filter(q => q.id !== quizId));
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Failed to delete quiz');
    }
  };

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
  };

  if (loading) {
    return (
      <div className="min-h-[calc(100vh-64px)] flex items-center justify-center">
        <div className="text-xl text-gray-600">Loading your quizzes...</div>
      </div>
    );
  }

  return (
    <div className="min-h-[calc(100vh-64px)] bg-gradient-to-br from-coral-50 via-peach-50 to-white py-12">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="mb-12">
          <h1 className="text-4xl sm:text-5xl font-bold text-gray-900 mb-4" data-testid="my-quizzes-title">
            My Quizzes
          </h1>
          <p className="text-lg text-gray-600">
            Manage all the quizzes you've created
          </p>
        </div>

        {quizzes.length === 0 ? (
          <div className="text-center py-16">
            <BookOpen className="w-16 h-16 text-gray-400 mx-auto mb-4" />
            <h3 className="text-xl font-semibold text-gray-900 mb-2">No quizzes yet</h3>
            <p className="text-gray-600 mb-6">Create your first quiz to get started!</p>
            <Button
              onClick={() => navigate('/create-quiz')}
              className="bg-gradient-to-r from-coral-500 to-peach-500 text-white hover:from-coral-600 hover:to-peach-600"
              data-testid="create-first-quiz-btn"
            >
              Create Quiz
            </Button>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {quizzes.map((quiz) => (
              <div
                key={quiz.id}
                className="bg-white rounded-2xl shadow-sm hover:shadow-md transition-all p-6 border border-gray-100"
                data-testid={`my-quiz-card-${quiz.id}`}
              >
                <div className="mb-4">
                  <h3 className="text-xl font-semibold text-gray-900 mb-2" data-testid={`my-quiz-title-${quiz.id}`}>
                    {quiz.title}
                  </h3>
                  {quiz.description && (
                    <p className="text-gray-600 text-sm line-clamp-2">
                      {quiz.description}
                    </p>
                  )}
                </div>

                <div className="flex items-center gap-4 text-sm text-gray-500 mb-4">
                  <div className="flex items-center gap-1">
                    <BookOpen className="w-4 h-4" />
                    <span>{quiz.question_count} questions</span>
                  </div>
                  <div className="flex items-center gap-1">
                    <Clock className="w-4 h-4" />
                    <span>{formatDate(quiz.created_at)}</span>
                  </div>
                </div>

                <div className="flex gap-2">
                  <Button
                    onClick={() => navigate(`/quiz/${quiz.id}`)}
                    variant="outline"
                    className="flex-1"
                    data-testid={`preview-quiz-btn-${quiz.id}`}
                  >
                    <Play className="w-4 h-4 mr-2" />
                    Preview
                  </Button>
                  <Button
                    onClick={() => handleDelete(quiz.id)}
                    variant="outline"
                    className="text-red-500 hover:text-red-600 hover:bg-red-50"
                    data-testid={`delete-quiz-btn-${quiz.id}`}
                  >
                    <Trash2 className="w-4 h-4" />
                  </Button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default MyQuizzesPage;
