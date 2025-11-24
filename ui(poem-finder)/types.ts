export interface Verse {
  first: string;  // The first hemistich (Sadr)
  second: string; // The second hemistich (Ajuz)
}

export interface Poem {
  title: string;
  poet: string;
  era: string;
  meter?: string;
  rhyme?: string;
  category?: string;
  verses: Verse[];
  description: string;
}

export interface SearchState {
  query: string;
  results: Poem[];
  loading: boolean;
  searched: boolean;
  error: string | null;
  rawAnswer?: string;
  interactionId?: string;
}