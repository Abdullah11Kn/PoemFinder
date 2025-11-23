import { Poem } from "../types";

// Get API URL from environment or use default


export const searchPoems = async (query: string, model?: string): Promise<Poem[]> => {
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

    return data.poems || [];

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