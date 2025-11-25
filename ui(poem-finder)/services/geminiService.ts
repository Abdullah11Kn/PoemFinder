import { Poem } from "../types";

// Get API URL from environment or use default


export const searchPoems = async (query: string, model?: string): Promise<{ poems: Poem[], rawAnswer?: string, interactionId?: string }> => {
  try {
    const API_URL = '/api/search';
    const response = await fetch(API_URL, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        query,
        model
      }),
    });

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      throw new Error(errorData.message || 'حدث خطأ أثناء البحث عن القصائد');
    }

    const data = await response.json();
    
    if (data.status === 'error') {
      throw new Error(data.message || 'حدث خطأ أثناء البحث عن القصائد');
    }

    return { 
      poems: data.poems || [], 
      rawAnswer: data.raw_answer,
      interactionId: data.interaction_id
    };

  } catch (error) {
    console.error("Error fetching poems:", error);
    
    // Check if it's a network error
    if (error instanceof TypeError && error.message.includes('fetch')) {
      throw new Error("تعذر الاتصال بالخادم. تأكد من تشغيل الخادم الخلفي.");
    }
    
    // Re-throw the error if it's already a formatted error
    if (error instanceof Error) {
      throw error;
    }
    
    throw new Error("حدث خطأ أثناء البحث عن القصائد. يرجى المحاولة مرة أخرى.");
  }
};

export const getRawAnswer = async (query: string, model?: string): Promise<string> => {
  try {
    const API_URL = '/api/raw-answer';
    const response = await fetch(API_URL, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        query,
        model
      }),
    });

    if (!response.ok) {
      let errorMessage = 'حدث خطأ أثناء الحصول على الإجابة';
      try {
        const errorData = await response.json();
        errorMessage = errorData.message || errorMessage;
      } catch (e) {
        // If JSON parse fails, try to get text
        const text = await response.text().catch(() => '');
        console.error(`API Error (${response.status}):`, text);
        errorMessage = `خطأ في الخادم (${response.status})`;
      }
      throw new Error(errorMessage);
    }

    const data = await response.json();
    
    if (data.status === 'error') {
      throw new Error(data.message || 'حدث خطأ أثناء الحصول على الإجابة');
    }

    return data.raw_answer || '';

  } catch (error) {
    console.error("Error fetching raw answer:", error);
    
    // Check if it's a network error
    if (error instanceof TypeError && error.message.includes('fetch')) {
      throw new Error("تعذر الاتصال بالخادم. تأكد من تشغيل الخادم الخلفي.");
    }
    
    // Re-throw the error if it's already a formatted error
    if (error instanceof Error) {
      throw error;
    }
    
    throw new Error("حدث خطأ أثناء الحصول على الإجابة. يرجى المحاولة مرة أخرى.");
  }
};

export const sendFeedback = async (
  interactionId: string,
  feedbackType: 'like' | 'best' | 'copy' | 'all_bad',
  poemId?: string,
  feedbackText?: string
): Promise<void> => {
  try {
    const API_URL = '/api/feedback';
    const response = await fetch(API_URL, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        interaction_id: interactionId,
        feedback_type: feedbackType,
        poem_id: poemId,
        feedback_text: feedbackText
      }),
    });

    if (!response.ok) {
      throw new Error('Failed to send feedback');
    }
  } catch (error) {
    console.error('Error sending feedback:', error);
    // Fail silently - we don't want to interrupt user flow
  }
};