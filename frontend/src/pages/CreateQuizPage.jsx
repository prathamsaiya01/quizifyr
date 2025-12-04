import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import { API } from '@/App';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import { toast } from 'sonner';
import { Plus, Trash2, Save } from 'lucide-react';

const CreateQuizPage = () => {
  const navigate = useNavigate();
  const [quizData, setQuizData] = useState({
    title: '',
    description: '',
    questions: [
      {
        question_text: '',
        options: ['', '', '', ''],
        correct_index: 0
      }
    ]
  });
  const [loading, setLoading] = useState(false);

  const handleAddQuestion = () => {
    setQuizData({
      ...quizData,
      questions: [
        ...quizData.questions,
        {
          question_text: '',
          options: ['', '', '', ''],
          correct_index: 0
        }
      ]
    });
  };

  const handleRemoveQuestion = (index) => {
    if (quizData.questions.length === 1) {
      toast.error('Quiz must have at least one question');
      return;
    }
    const newQuestions = quizData.questions.filter((_, i) => i !== index);
    setQuizData({ ...quizData, questions: newQuestions });
  };

  const handleQuestionChange = (index, field, value) => {
    const newQuestions = [...quizData.questions];
    newQuestions[index][field] = value;
    setQuizData({ ...quizData, questions: newQuestions });
  };

  const handleOptionChange = (questionIndex, optionIndex, value) => {
    const newQuestions = [...quizData.questions];
    newQuestions[questionIndex].options[optionIndex] = value;
    setQuizData({ ...quizData, questions: newQuestions });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    // Validation
    if (!quizData.title.trim()) {
      toast.error('Please enter a quiz title');
      return;
    }

    for (let i = 0; i < quizData.questions.length; i++) {
      const q = quizData.questions[i];
      if (!q.question_text.trim()) {
        toast.error(`Please enter text for question ${i + 1}`);
        return;
      }
      for (let j = 0; j < q.options.length; j++) {
        if (!q.options[j].trim()) {
          toast.error(`Please fill all options for question ${i + 1}`);
          return;
        }
      }
    }

    setLoading(true);
    try {
      const response = await axios.post(`${API}/quizzes`, quizData);
      toast.success('Quiz created successfully!');
      navigate(`/quiz/${response.data.id}`);
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Failed to create quiz');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-[calc(100vh-64px)] bg-gradient-to-br from-coral-50 via-peach-50 to-white py-12">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="mb-8">
          <h1 className="text-4xl font-bold text-gray-900 mb-2" data-testid="create-quiz-title">Create New Quiz</h1>
          <p className="text-gray-600">Build an engaging quiz to share with others</p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-8">
          <div className="bg-white rounded-2xl shadow-sm p-6">
            <div className="space-y-4">
              <div>
                <Label htmlFor="title">Quiz Title *</Label>
                <Input
                  id="title"
                  placeholder="Enter quiz title"
                  value={quizData.title}
                  onChange={(e) => setQuizData({ ...quizData, title: e.target.value })}
                  className="mt-1"
                  data-testid="quiz-title-input"
                />
              </div>

              <div>
                <Label htmlFor="description">Description (Optional)</Label>
                <Textarea
                  id="description"
                  placeholder="Brief description of your quiz"
                  value={quizData.description}
                  onChange={(e) => setQuizData({ ...quizData, description: e.target.value })}
                  className="mt-1"
                  rows={3}
                  data-testid="quiz-description-input"
                />
              </div>
            </div>
          </div>

          {quizData.questions.map((question, qIndex) => (
            <div key={qIndex} className="bg-white rounded-2xl shadow-sm p-6" data-testid={`question-card-${qIndex}`}>
              <div className="flex justify-between items-center mb-4">
                <h3 className="text-lg font-semibold text-gray-900">Question {qIndex + 1}</h3>
                <Button
                  type="button"
                  variant="ghost"
                  size="sm"
                  onClick={() => handleRemoveQuestion(qIndex)}
                  disabled={quizData.questions.length === 1}
                  data-testid={`remove-question-btn-${qIndex}`}
                >
                  <Trash2 className="w-4 h-4 text-red-500" />
                </Button>
              </div>

              <div className="space-y-4">
                <div>
                  <Label>Question Text *</Label>
                  <Textarea
                    placeholder="Enter your question"
                    value={question.question_text}
                    onChange={(e) => handleQuestionChange(qIndex, 'question_text', e.target.value)}
                    className="mt-1"
                    rows={2}
                    data-testid={`question-text-${qIndex}`}
                  />
                </div>

                <div>
                  <Label>Options *</Label>
                  <div className="space-y-2 mt-1">
                    {question.options.map((option, oIndex) => (
                      <div key={oIndex} className="flex items-center gap-2">
                        <input
                          type="radio"
                          name={`correct-${qIndex}`}
                          checked={question.correct_index === oIndex}
                          onChange={() => handleQuestionChange(qIndex, 'correct_index', oIndex)}
                          className="w-4 h-4 text-coral-500 focus:ring-coral-500"
                          data-testid={`correct-option-radio-${qIndex}-${oIndex}`}
                        />
                        <Input
                          placeholder={`Option ${oIndex + 1}`}
                          value={option}
                          onChange={(e) => handleOptionChange(qIndex, oIndex, e.target.value)}
                          data-testid={`option-input-${qIndex}-${oIndex}`}
                        />
                      </div>
                    ))}
                  </div>
                  <p className="text-sm text-gray-500 mt-2">Select the radio button for the correct answer</p>
                </div>
              </div>
            </div>
          ))}

          <div className="flex gap-4">
            <Button
              type="button"
              variant="outline"
              onClick={handleAddQuestion}
              className="flex-1"
              data-testid="add-question-btn"
            >
              <Plus className="w-4 h-4 mr-2" />
              Add Question
            </Button>

            <Button
              type="submit"
              disabled={loading}
              className="flex-1 bg-gradient-to-r from-coral-500 to-peach-500 text-white hover:from-coral-600 hover:to-peach-600"
              data-testid="save-quiz-btn"
            >
              <Save className="w-4 h-4 mr-2" />
              {loading ? 'Creating...' : 'Create Quiz'}
            </Button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default CreateQuizPage;
