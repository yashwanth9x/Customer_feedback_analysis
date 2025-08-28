# app/sentiment/service.py
import time
from typing import List
from .model_loader import get_sentiment_pipeline, MODEL_VERSION, detect_aspects, ISSUE_TAXONOMY
from .schema import (
    SentimentRequest, SentimentResponse, SentimentResult, AspectSentiment, AspectSpan,
    IssueDetectRequest, IssueDetectResponse, IssueDetectResult, IssueItem, IssueSpan
)

class SentimentService:
    @staticmethod
    def classify(req: SentimentRequest) -> SentimentResponse:
        pipe = get_sentiment_pipeline()
        results = []
        latencies = []
        
        for item in req.items:
            start_time = time.time()
            
            try:
                # Get sentiment prediction - use the pipeline directly
                prediction = pipe(item.text)
                
                # Process sentiment results
                if prediction and len(prediction) > 0:
                    result = prediction[0]
                    
                    # Handle different model output formats
                    if isinstance(result, dict):
                        raw_label = result.get("label", "NEUTRAL").lower()
                        confidence = float(result.get("score", 0.5))
                    else:
                        raw_label = str(result).lower()
                        confidence = 0.5
                    
                    # Normalize labels based on common model outputs
                    if any(pos in raw_label for pos in ["pos", "positive", "4 star", "5 star"]):
                        label = "pos"
                    elif any(neg in raw_label for neg in ["neg", "negative", "1 star", "2 star"]):
                        label = "neg"
                    else:
                        label = "neu"
                        
                else:
                    label, confidence = "neu", 0.5
                    
            except Exception as e:
                print(f"Sentiment prediction error for item {item.id}: {e}")
                label, confidence = "neu", 0.5
            
            # Detect aspects
            aspect_results = []
            try:
                detected_aspects = detect_aspects(item.text, item.locale)
                for aspect, a_label, a_conf, spans in detected_aspects:
                    aspect_results.append(AspectSentiment(
                        aspect=aspect,
                        label=a_label,
                        confidence=round(a_conf, 3),
                        spans=[
                            AspectSpan(start=s, end=e, text=item.text[s:e]) 
                            for s, e in spans
                        ]
                    ))
            except Exception as e:
                print(f"Aspect detection error for item {item.id}: {e}")
            
            latency_ms = int((time.time() - start_time) * 1000)
            latencies.append(latency_ms)
            
            results.append(SentimentResult(
                id=item.id,
                label=label,
                confidence=round(confidence, 3),
                aspects=aspect_results,
                locale=item.locale,
                channel=item.channel,
                trace_id=item.trace_id,
                model_version=MODEL_VERSION,
                latency_ms=latency_ms,
                schema_version=req.schema_version
            ))
        
        # Calculate P95 latency
        p95_latency = None
        if latencies:
            latencies.sort()
            p95_idx = int(0.95 * len(latencies))
            p95_latency = latencies[min(p95_idx, len(latencies) - 1)]
        
        return SentimentResponse(
            results=results, 
            model_version=MODEL_VERSION,
            p95_latency_ms=p95_latency
        )

class IssueService:
    @staticmethod
    def detect(req: IssueDetectRequest) -> IssueDetectResponse:
        results = []
        latencies = []
        
        for item in req.items:
            start_time = time.time()
            issues = []
            
            # Detect issues using aspect detection
            try:
                detected_aspects = detect_aspects(item.text, item.locale)
                for aspect, a_label, a_conf, spans in detected_aspects:
                    # Only create issues for negative aspects
                    if a_label == "neg" and a_conf > 0.3:  # Confidence threshold
                        taxonomy_path = ISSUE_TAXONOMY.get(aspect, "other/unspecified")
                        issue_id = f"iss-{abs(hash(f'{aspect}_{taxonomy_path}')) % 10000:04d}"
                        
                        issues.append(IssueItem(
                            id=issue_id,
                            issue_id=issue_id,
                            taxonomy_path=taxonomy_path,
                            confidence=round(a_conf, 3),
                            spans=[
                                IssueSpan(start=s, end=e, text=item.text[s:e]) 
                                for s, e in spans
                            ]
                        ))
            except Exception as e:
                print(f"Issue detection error for item {item.id}: {e}")
            
            latency_ms = int((time.time() - start_time) * 1000)
            latencies.append(latency_ms)
            
            results.append(IssueDetectResult(
                id=item.id,
                issues=issues,
                locale=item.locale,
                channel=item.channel,
                trace_id=item.trace_id,
                latency_ms=latency_ms,
                model_version=MODEL_VERSION,
                schema_version=req.schema_version
            ))
        
        # Calculate P95 latency
        p95_latency = None
        if latencies:
            latencies.sort()
            p95_idx = int(0.95 * len(latencies))
            p95_latency = latencies[min(p95_idx, len(latencies) - 1)]
        
        return IssueDetectResponse(
            results=results, 
            model_version=MODEL_VERSION,
            p95_latency_ms=p95_latency
        )