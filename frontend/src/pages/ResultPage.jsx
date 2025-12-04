import React from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { CheckCircle, XCircle, Home, RotateCcw } from 'lucide-react';

const ResultPage = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const { result, quiz } = location.state || {};

  if (!result || !quiz) {
    navigate('/');
    return null;
  }

  const percentage = Math.round((result.score / result.total) * 100);

  return (
    <div className="min-h-[calc(100vh-64px)] bg-gradient-to-br from-coral-50 via-peach-50 to-white py-12">
      <div className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Score Card */}
        <div className="bg-white rounded-2xl shadow-lg p-8 mb-8 text-center">
          <div className="w-24 h-24 mx-auto mb-6 bg-gradient-to-br from-coral-400 to-peach-400 rounded-full flex items-center justify-center">
            <span className="text-4xl font-bold text-white">{percentage}%</span>
          </div>
          <h1 className="text-3xl font-bold text-gray-900 mb-2" data-testid="result-title">Quiz Completed!</h1>
          <p className="text-xl text-gray-600 mb-4">
            You scored <span className="font-bold text-coral-500" data-testid="result-score">{result.score}</span> out of{' '}
            <span className="font-bold" data-testid="result-total">{result.total}</span>
          </p>
          <p className="text-gray-600">{quiz.title}</p>
        </div>

        {/* Answers Review */}
        <div className="space-y-4">
          <h2 className="text-2xl font-bold text-gray-900 mb-4">Review Answers</h2>
          {quiz.questions.map((question, index) => {
            const userAnswer = result.answers.find(a => a.question_index === index);
            const isCorrect = userAnswer?.selected_index === question.correct_index;

            return (
              <div
                key={index}
                className="bg-white rounded-2xl shadow-sm p-6"
                data-testid={`result-question-${index}`}
              >
                <div className="flex items-start gap-3 mb-4">
                  {isCorrect ? (
                    <CheckCircle className="w-6 h-6 text-green-500 flex-shrink-0 mt-1" data-testid={`correct-icon-${index}`} />
                  ) : (
                    <XCircle className="w-6 h-6 text-red-500 flex-shrink-0 mt-1" data-testid={`incorrect-icon-${index}`} />
                  )}
                  <div className="flex-1">
                    <h3 className="font-semibold text-gray-900 mb-3">
                      Question {index + 1}: {question.question_text}
                    </h3>

                    <div className="space-y-2">
                      {question.options.map((option, optIndex) => {
                        const isUserAnswer = userAnswer?.selected_index === optIndex;
                        const isCorrectAnswer = question.correct_index === optIndex;

                        let bgColor = 'bg-gray-50';
                        let textColor = 'text-gray-700';
                        let borderColor = 'border-gray-200';

                        if (isCorrectAnswer) {
                          bgColor = 'bg-green-50';
                          textColor = 'text-green-800';
                          borderColor = 'border-green-300';
                        } else if (isUserAnswer && !isCorrect) {
                          bgColor = 'bg-red-50';
                          textColor = 'text-red-800';
                          borderColor = 'border-red-300';
                        }

                        return (
                          <div
                            key={optIndex}
                            className={`p-3 rounded-lg border ${bgColor} ${textColor} ${borderColor}`}
                            data-testid={`answer-option-${index}-${optIndex}`}
                          >
                            <div className="flex items-center gap-2">
                              {isCorrectAnswer && (
                                <CheckCircle className="w-4 h-4 text-green-500" />
                              )}
                              {isUserAnswer && !isCorrectAnswer && (
                                <XCircle className="w-4 h-4 text-red-500" />
                              )}
                              <span className="font-medium">{option}</span>
                              {isUserAnswer && <span className="text-xs">(Your answer)</span>}
                              {isCorrectAnswer && <span className="text-xs">(Correct)</span>}
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  </div>
                </div>
              </div>
            );
          })}
        </div>

        {/* Actions */}
        <div className="mt-8 flex gap-4">
          <Button
            onClick={() => navigate('/quizzes')}
            variant="outline"
            className="flex-1"
            data-testid="browse-more-btn"
          >
            <Home className="w-4 h-4 mr-2" />
            Browse More Quizzes
          </Button>
          <Button
            onClick={() => navigate(`/quiz/${quiz.id}`)}
            className="flex-1 bg-gradient-to-r from-coral-500 to-peach-500 text-white hover:from-coral-600 hover:to-peach-600"
            data-testid="retake-quiz-btn"
          >
            <RotateCcw className="w-4 h-4 mr-2" />
            Retake Quiz
          </Button>
        </div>
      </div>
    </div>
  );
};

export default ResultPage;
