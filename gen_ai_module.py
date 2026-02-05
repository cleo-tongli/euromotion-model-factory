"""
Enhanced GenAI Module for EuroMotion Model Factory
Implements structured output, confidence scoring, and multi-dimensional risk assessment
"""

import re
import json
from typing import Dict, List, Tuple
from config import AIConfig


class DataInterpreter:
    """
    Advanced AI-powered text interpreter with:
    - Structured JSON output
    - Confidence scoring
    - Multi-dimensional risk assessment
    - Falsifiable hypotheses generation
    """
    
    def __init__(self):
        self.risk_keywords = AIConfig.RISK_KEYWORDS
        self.positive_keywords = AIConfig.POSITIVE_KEYWORDS
        self.min_confidence = AIConfig.MIN_CONFIDENCE_THRESHOLD
    
    def parse_supplier_email(self, email_text: str) -> Dict:
        """
        Enhanced parsing with structured output and confidence scoring.
        
        Args:
            email_text: The supplier email or news text
            
        Returns:
            Structured dictionary with risk assessment and confidence scores
        """
        if not email_text or len(email_text.strip()) == 0:
            return self._empty_response()
        
        email_text_lower = email_text.lower()
        
        # Extract risk signals
        risk_analysis = self._analyze_risks(email_text, email_text_lower)
        
        # Extract positive signals
        positive_analysis = self._analyze_positive_signals(email_text, email_text_lower)
        
        # Determine dominant signal
        if risk_analysis["severity"] > 0 and risk_analysis["severity"] >= positive_analysis["impact"] * 10:
            # Risk dominates
            result = self._build_risk_response(risk_analysis, email_text)
        elif positive_analysis["impact"] > 0:
            # Positive signal
            result = self._build_positive_response(positive_analysis, email_text)
        else:
            # Neutral
            result = self._empty_response()
        
        # Add metadata
        result["text_length"] = len(email_text)
        result["keywords_found"] = risk_analysis["keywords"] + positive_analysis["keywords"]
        
        return result
    
    def _analyze_risks(self, original_text: str, text_lower: str) -> Dict:
        """Analyze text for risk keywords and quantify impact."""
        found_keywords = []
        total_severity = 0
        max_severity = 0
        source_quotes = []
        
        for keyword, props in self.risk_keywords.items():
            if keyword in text_lower:
                found_keywords.append(keyword)
                severity = props["severity"]
                weight = props["weight"]
                
                total_severity += severity * weight
                max_severity = max(max_severity, severity)
                
                # Extract quote containing the keyword
                quote = self._extract_quote(original_text, keyword)
                if quote:
                    source_quotes.append(quote)
        
        # Calculate reliability adjustment
        if found_keywords:
            # Each keyword reduces reliability
            reliability_adjustment = -min(len(found_keywords) * 0.15, 0.5)
        else:
            reliability_adjustment = 0.0
        
        # Estimate duration based on severity
        if max_severity >= 8:
            duration_weeks = 4
        elif max_severity >= 6:
            duration_weeks = 2
        else:
            duration_weeks = 1
        
        # Calculate confidence based on number of keywords and text length
        confidence = self._calculate_confidence(
            keywords_count=len(found_keywords),
            text_length=len(original_text),
            has_quotes=len(source_quotes) > 0
        )
        
        return {
            "keywords": found_keywords,
            "severity": min(total_severity, 10),
            "reliability_adjustment": reliability_adjustment,
            "duration_weeks": duration_weeks,
            "probability": min(len(found_keywords) * 0.25, 0.95),
            "confidence": confidence,
            "source_quotes": source_quotes[:3],  # Limit to 3 quotes
        }
    
    def _analyze_positive_signals(self, original_text: str, text_lower: str) -> Dict:
        """Analyze text for positive keywords."""
        found_keywords = []
        total_impact = 0
        source_quotes = []
        
        for keyword, props in self.positive_keywords.items():
            if keyword in text_lower:
                found_keywords.append(keyword)
                impact = props["impact"]
                weight = props["weight"]
                
                total_impact += impact * weight
                
                quote = self._extract_quote(original_text, keyword)
                if quote:
                    source_quotes.append(quote)
        
        # Calculate reliability improvement
        reliability_adjustment = min(total_impact, 0.2)
        
        confidence = self._calculate_confidence(
            keywords_count=len(found_keywords),
            text_length=len(original_text),
            has_quotes=len(source_quotes) > 0
        )
        
        return {
            "keywords": found_keywords,
            "impact": total_impact,
            "reliability_adjustment": reliability_adjustment,
            "confidence": confidence,
            "source_quotes": source_quotes[:3],
        }
    
    def _extract_quote(self, text: str, keyword: str, context_chars: int = 80) -> str:
        """Extract a quote containing the keyword with context."""
        text_lower = text.lower()
        keyword_lower = keyword.lower()
        
        pos = text_lower.find(keyword_lower)
        if pos == -1:
            return ""
        
        # Get context around keyword
        start = max(0, pos - context_chars // 2)
        end = min(len(text), pos + len(keyword) + context_chars // 2)
        
        quote = text[start:end].strip()
        
        # Add ellipsis if truncated
        if start > 0:
            quote = "..." + quote
        if end < len(text):
            quote = quote + "..."
        
        return quote
    
    def _calculate_confidence(
        self,
        keywords_count: int,
        text_length: int,
        has_quotes: bool
    ) -> float:
        """
        Calculate confidence score for the analysis.
        
        Factors:
        - Number of keywords found
        - Text length (more context = higher confidence)
        - Presence of extractable quotes
        """
        # Base confidence from keywords
        keyword_confidence = min(keywords_count * 0.25, 0.6)
        
        # Bonus for sufficient text length
        if text_length > 100:
            length_bonus = 0.2
        elif text_length > 50:
            length_bonus = 0.1
        else:
            length_bonus = 0.0
        
        # Bonus for quotes
        quote_bonus = 0.1 if has_quotes else 0.0
        
        total_confidence = keyword_confidence + length_bonus + quote_bonus
        
        return min(total_confidence, 0.95)
    
    def _build_risk_response(self, risk_analysis: Dict, original_text: str) -> Dict:
        """Build structured response for risk scenario."""
        keywords_str = ", ".join(risk_analysis["keywords"])
        
        # Generate hypothesis (falsifiable prediction)
        hypothesis = self._generate_hypothesis(
            risk_type="disruption",
            reliability_change=risk_analysis["reliability_adjustment"],
            duration=risk_analysis["duration_weeks"]
        )
        
        # Generate summary
        summary = (
            f"Risk Detected! Keywords found: {keywords_str}. "
            f"Supplier reliability likely to drop by {abs(risk_analysis['reliability_adjustment'])*100:.0f}% "
            f"for approximately {risk_analysis['duration_weeks']} weeks."
        )
        
        print(f"🤖 GenAI Agent: Detected supply risk in text. Adjusting model parameters...")
        print(f"   Confidence: {risk_analysis['confidence']:.0%} | Severity: {risk_analysis['severity']:.1f}/10")
        
        return {
            "risk_detected": True,
            "signal_type": "negative",
            "severity": risk_analysis["severity"],
            "duration_weeks": risk_analysis["duration_weeks"],
            "probability": risk_analysis["probability"],
            "reliability_adjustment": risk_analysis["reliability_adjustment"],
            "lead_time_adjustment": risk_analysis["duration_weeks"],
            "confidence_score": risk_analysis["confidence"],
            "source_quotes": risk_analysis["source_quotes"],
            "hypothesis": hypothesis,
            "summary": summary,
            "keywords_detected": risk_analysis["keywords"],
        }
    
    def _build_positive_response(self, positive_analysis: Dict, original_text: str) -> Dict:
        """Build structured response for positive scenario."""
        keywords_str = ", ".join(positive_analysis["keywords"])
        
        hypothesis = self._generate_hypothesis(
            risk_type="improvement",
            reliability_change=positive_analysis["reliability_adjustment"],
            duration=4
        )
        
        summary = (
            f"Positive Signal! Keywords found: {keywords_str}. "
            f"Supplier reliability likely to improve by {positive_analysis['reliability_adjustment']*100:.0f}%."
        )
        
        print(f"🤖 GenAI Agent: Detected positive supply signal. Adjusting model parameters...")
        print(f"   Confidence: {positive_analysis['confidence']:.0%}")
        
        return {
            "risk_detected": False,
            "signal_type": "positive",
            "severity": 0,
            "duration_weeks": 0,
            "probability": 0.8,
            "reliability_adjustment": positive_analysis["reliability_adjustment"],
            "lead_time_adjustment": 0,
            "confidence_score": positive_analysis["confidence"],
            "source_quotes": positive_analysis["source_quotes"],
            "hypothesis": hypothesis,
            "summary": summary,
            "keywords_detected": positive_analysis["keywords"],
        }
    
    def _empty_response(self) -> Dict:
        """Return empty/neutral response."""
        return {
            "risk_detected": False,
            "signal_type": "neutral",
            "severity": 0,
            "duration_weeks": 0,
            "probability": 0.0,
            "reliability_adjustment": 0.0,
            "lead_time_adjustment": 0,
            "confidence_score": 0.0,
            "source_quotes": [],
            "hypothesis": "No significant supply chain signals detected in the provided text.",
            "summary": "No significant supply chain signals detected.",
            "keywords_detected": [],
        }
    
    def _generate_hypothesis(
        self,
        risk_type: str,
        reliability_change: float,
        duration: int
    ) -> str:
        """
        Generate a falsifiable hypothesis based on the analysis.
        
        This follows the "Falsifiable Prompting" strategy from the academic report.
        """
        if risk_type == "disruption":
            new_reliability = max(0.1, 1.0 + reliability_change)
            hypothesis = (
                f"HYPOTHESIS: Supplier reliability will decrease to approximately "
                f"{new_reliability:.0%} for a duration of {duration} weeks, "
                f"resulting in increased inventory depletion and potential backlog accumulation. "
                f"This can be validated by monitoring actual delivery performance over the next {duration} weeks."
            )
        elif risk_type == "improvement":
            new_reliability = min(1.0, 1.0 + reliability_change)
            hypothesis = (
                f"HYPOTHESIS: Supplier reliability will improve to approximately "
                f"{new_reliability:.0%} in the coming weeks, "
                f"resulting in better inventory stability and reduced backlog risk. "
                f"This can be validated by monitoring delivery lead times and on-time performance."
            )
        else:
            hypothesis = "No testable hypothesis generated."
        
        return hypothesis
    
    def export_to_json(self, analysis_result: Dict, filepath: str = None) -> str:
        """
        Export analysis result to JSON format.
        
        Args:
            analysis_result: The result from parse_supplier_email()
            filepath: Optional file path to save JSON
        
        Returns:
            JSON string
        """
        json_str = json.dumps(analysis_result, indent=2)
        
        if filepath:
            with open(filepath, 'w') as f:
                f.write(json_str)
        
        return json_str


if __name__ == "__main__":
    print("=== Enhanced GenAI Module Test ===\n")
    
    interpreter = DataInterpreter()
    
    # Test 1: Risk scenario
    print("Test 1: Risk Detection")
    risk_text = "URGENT: Major storm has caused severe delays in chip deliveries. Factory operations halted due to quality issues."
    result1 = interpreter.parse_supplier_email(risk_text)
    print(f"\nResult:")
    print(f"  Signal Type: {result1['signal_type']}")
    print(f"  Severity: {result1['severity']:.1f}/10")
    print(f"  Reliability Adjustment: {result1['reliability_adjustment']:+.2f}")
    print(f"  Confidence: {result1['confidence_score']:.0%}")
    print(f"  Hypothesis: {result1['hypothesis'][:100]}...")
    
    # Test 2: Positive scenario
    print("\n" + "="*60)
    print("Test 2: Positive Signal Detection")
    positive_text = "Good news! Supplier reports capacity increase and deliveries ahead of schedule with surplus inventory available."
    result2 = interpreter.parse_supplier_email(positive_text)
    print(f"\nResult:")
    print(f"  Signal Type: {result2['signal_type']}")
    print(f"  Reliability Adjustment: {result2['reliability_adjustment']:+.2f}")
    print(f"  Confidence: {result2['confidence_score']:.0%}")
    
    # Test 3: Export to JSON
    print("\n" + "="*60)
    print("Test 3: JSON Export")
    json_output = interpreter.export_to_json(result1)
    print("JSON Output (first 200 chars):")
    print(json_output[:200] + "...")
