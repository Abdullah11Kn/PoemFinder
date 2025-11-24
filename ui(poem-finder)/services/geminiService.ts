import { Poem } from "../types";

// Get API URL from environment or use default


export const searchPoems = async (query: string, model?: string): Promise<{ poems: Poem[], rawAnswer?: string }> => {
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
      rawAnswer: data.raw_answer 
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
      const errorData = await response.json().catch(() => ({}));
      throw new Error(errorData.message || 'حدث خطأ أثناء الحصول على الإجابة');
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