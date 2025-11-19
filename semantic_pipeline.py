"""
Enhanced PoemFinder with Semantic Search Integration
This module extends the main pipeline with semantic similarity scoring.
"""

from typing import Dict, List, Optional
import pandas as pd
from main import PoemFinder
from embeddings import SemanticSearchEngine


class EnhancedPoemFinder(PoemFinder):
    """Enhanced PoemFinder with semantic search capabilities."""

    def __init__(
        self,
        dataset_path: str = "AraPoems_Dataset.csv",
        ollama_model: str = "iKhalid/ALLaM:7b",
        ollama_url: str = "http://localhost:11434",
        semantic_db_path: str = "./chroma_db",
        semantic_weight: float = 0.3
    ):
        """
        Initialize Enhanced PoemFinder with semantic search.

        Args:
            dataset_path: Path to the AraPoems_Dataset.csv file
            ollama_model: Name of the Ollama model
            ollama_url: URL of Ollama server
            semantic_db_path: Path to ChromaDB storage
            semantic_weight: Weight for semantic similarity in final scoring (0.0-1.0)
                           0.3 means 30% semantic + 70% keyword/emotional
        """
        super().__init__(dataset_path, ollama_model, ollama_url)
        self.semantic_weight = semantic_weight

        # Initialize semantic search engine
        print("Initializing semantic search engine...")
        self.semantic_engine = SemanticSearchEngine(db_path=semantic_db_path)
        print(f"Semantic engine loaded: {self.semantic_engine.get_collection_stats()}")

    def process_query_enhanced(
        self,
        user_query: str,
        top_k: int = 5,
        use_semantic: bool = True,
        use_metadata_filter: bool = True
    ) -> Dict:
        """
        Enhanced two-stage pipeline with semantic search integration.

        Args:
            user_query: User's question in Arabic
            top_k: Number of poems to return
            use_semantic: Whether to include semantic search (True by default)
            use_metadata_filter: Whether to use metadata filtering (True by default)

        Returns:
            Dictionary with results including semantic scores
        """
        print("=" * 70)
        print("🎯 Processing your query with semantic search...")
        print("=" * 70)

        result = {}

        # Stage 1: Extract metadata and filter (if enabled)
        if use_metadata_filter:
            print("\n📊 STAGE 1: Extracting metadata and filtering...")
            print("-" * 70)

            metadata = self.parser.parse_metadata(user_query)
            result['metadata'] = metadata

            # Check if poet was requested but not found
            if metadata.get("poet") and not metadata.get("poet_found"):
                print(f"❌ No poems found by '{metadata['poet']}'")
                return {
                    "status": "error",
                    "message": f"شاعر '{metadata['poet']}' غير موجود"
                }

            # Filter poems by metadata
            filtered_df = self.indexer.filter_poems(
                poet=metadata.get("poet"),
                meter=metadata.get("meter"),
                submeter=metadata.get("submeter"),
                era=metadata.get("era"),
                rhyme=metadata.get("rhyme"),
                poem_type=metadata.get("type"),
                gender=metadata.get("gender"),
            )

            if len(filtered_df) == 0:
                print("⚠️  No poems match criteria")
                return {
                    "status": "no_matches",
                    "message": "لا توجد قصائد تطابق المعايير"
                }

            print(f"✅ Filtered to {len(filtered_df)} poems")
        else:
            # Use all poems if no metadata filtering
            filtered_df = self.indexer.poems_df.copy()

        # Stage 2: Semantic search (if enabled)
        if use_semantic:
            print("\n🔍 STAGE 2: Performing semantic search...")
            print("-" * 70)

            semantic_results = self.semantic_engine.semantic_search(
                query=user_query,
                top_k=top_k * 2  # Get more to allow combining with other methods
            )

            print(f"✅ Found {len(semantic_results)} semantically similar poems")
            result['semantic_results'] = semantic_results

        # Stage 3: Emotional analysis (original Stage 2)
        print("\n💭 STAGE 3: Analyzing emotions and themes...")
        print("-" * 70)

        emotional_analysis = self._analyze_emotions(user_query)
        result['emotional_analysis'] = emotional_analysis

        # Combine results using weighted scoring
        if use_semantic:
            poems = self._combine_results_with_semantic(
                filtered_df,
                semantic_results,
                emotional_analysis,
                top_k
            )
        else:
            scored_poems = self._score_poems(filtered_df, emotional_analysis)
            poems = scored_poems[:top_k]

        result.update({
            "status": "success",
            "user_query": user_query,
            "poems": poems,
            "poem_count": len(poems),
            "total_match_count": len(filtered_df),
            "semantic_enabled": use_semantic,
            "metadata_filter_enabled": use_metadata_filter
        })

        return result

    def _combine_results_with_semantic(
        self,
        filtered_df: pd.DataFrame,
        semantic_results: List[Dict],
        emotional_analysis: Optional[Dict],
        top_k: int
    ) -> List[Dict]:
        """
        Combine semantic search results with emotional/keyword scoring.

        Args:
            filtered_df: Poems from metadata filtering
            semantic_results: Results from semantic search
            emotional_analysis: Emotional analysis from LLM
            top_k: Number of results to return

        Returns:
            List of poems scored by combined method
        """
        # Create a dictionary to track scores
        poem_scores = {}

        # Add semantic scores
        for idx, result in enumerate(semantic_results):
            poem_id = result['poem_id']
            semantic_score = result['similarity_score']

            # Weight the semantic score
            weighted_semantic = semantic_score * self.semantic_weight

            if poem_id not in poem_scores:
                poem_scores[poem_id] = {
                    'poem_data': result,
                    'semantic_score': semantic_score,
                    'weighted_semantic': weighted_semantic,
                    'emotional_score': 0,
                    'weighted_emotional': 0,
                    'total_score': 0
                }
            else:
                poem_scores[poem_id]['semantic_score'] = semantic_score
                poem_scores[poem_id]['weighted_semantic'] = weighted_semantic

        # Add emotional scores from filtered DataFrame
        if emotional_analysis and len(filtered_df) > 0:
            scored_poems = self._score_poems(filtered_df, emotional_analysis)

            for poem in scored_poems:
                poem_id = poem.get('poem_id')
                if poem_id:
                    emotional_score = poem.get('score', 0)
                    weighted_emotional = emotional_score * (1 - self.semantic_weight)

                    if poem_id not in poem_scores:
                        poem_scores[poem_id] = {
                            'poem_data': poem,
                            'semantic_score': 0,
                            'weighted_semantic': 0,
                            'emotional_score': emotional_score,
                            'weighted_emotional': weighted_emotional,
                            'total_score': 0
                        }
                    else:
                        poem_scores[poem_id]['emotional_score'] = emotional_score
                        poem_scores[poem_id]['weighted_emotional'] = weighted_emotional
                        poem_scores[poem_id]['poem_data'] = poem

        # Calculate total scores and sort
        for poem_id, scores in poem_scores.items():
            scores['total_score'] = scores['weighted_semantic'] + scores['weighted_emotional']

        # Sort by total score and return top k
        sorted_poems = sorted(
            poem_scores.values(),
            key=lambda x: x['total_score'],
            reverse=True
        )[:top_k]

        # Format output
        formatted_poems = []
        for poem_entry in sorted_poems:
            poem = poem_entry['poem_data'].copy()
            poem['semantic_similarity'] = poem_entry['semantic_score']
            poem['emotional_relevance'] = poem_entry['emotional_score']
            poem['combined_score'] = poem_entry['total_score']
            formatted_poems.append(poem)

        return formatted_poems

    def display_enhanced_results(self, result: Dict):
        """Display enhanced results with semantic information."""
        if result.get('status') != 'success':
            print(f"\n❌ Error: {result.get('message', 'Unknown error')}")
            return

        print("\n" + "=" * 70)
        print("📜 RESULTS")
        print("=" * 70)

        poems = result.get('poems', [])
        for idx, poem in enumerate(poems, 1):
            print(f"\n{idx}. {poem.get('first_hemistich', 'N/A')}")
            print(f"   Poet: {poem.get('poet', 'Unknown')}")
            print(f"   Meter: {poem.get('meter', 'Unknown')}")

            # Show semantic similarity if available
            if 'semantic_similarity' in poem:
                print(f"   Semantic Match: {poem['semantic_similarity']:.2%}")

            # Show emotional relevance if available
            if 'emotional_relevance' in poem:
                print(f"   Emotional Match: {poem['emotional_relevance']:.2%}")

            # Show combined score if available
            if 'combined_score' in poem:
                print(f"   Combined Score: {poem['combined_score']:.2%}")

        print("\n" + "=" * 70)
        print(f"Found {result['poem_count']} poems (from {result['total_match_count']} candidates)")
        if result.get('semantic_enabled'):
            print("✅ Semantic search enabled")
        if result.get('metadata_filter_enabled'):
            print("✅ Metadata filtering enabled")
