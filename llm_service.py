"""
LLM Integration Service
Handles OpenAI API calls with fallback to mock responses
"""

import os
import openai
from typing import List, Dict
from dotenv import load_dotenv

load_dotenv()

class LLMService:
    def __init__(self):
        self.client = None
        self.use_openai = os.getenv("OPENAI_API_KEY") is not None
        
        if self.use_openai:
            openai.api_key = os.getenv("OPENAI_API_KEY")
            self.client = openai.OpenAI()
    
    def generate_response(self, user_message: str, system_prompt: str, context: List[Dict]) -> str:
        """Generate AI response using OpenAI or fallback to mock"""
        
        if self.use_openai and self.client:
            try:
                return self._openai_response(user_message, system_prompt, context)
            except Exception as e:
                print(f"OpenAI API error: {e}, falling back to mock")
                return self._mock_response(user_message, system_prompt, context)
        else:
            return self._mock_response(user_message, system_prompt, context)
    
    def _openai_response(self, user_message: str, system_prompt: str, context: List[Dict]) -> str:
        """Generate response using OpenAI API"""
        
        # Build conversation history
        messages = [{"role": "system", "content": system_prompt}]
        
        # Add recent context
        for msg in context[-3:]:  # Last 3 messages for context
            messages.append({"role": "user", "content": msg.get("user_message", "")})
            messages.append({"role": "assistant", "content": msg.get("ai_response", "")})
        
        # Add current message
        messages.append({"role": "user", "content": user_message})
        
        response = self.client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=messages,
            max_tokens=300,
            temperature=0.7
        )
        
        return response.choices[0].message.content.strip()
    
    def _mock_response(self, user_message: str, system_prompt: str, context: List[Dict]) -> str:
        """Fallback mock responses for demo"""
        
        context_summary = f"(Context: {len(context)} previous messages)"
        
        if "therapist" in system_prompt.lower():
            if any(word in user_message.lower() for word in ["sad", "depressed", "anxious", "worry"]):
                return f"I hear that you're going through a difficult time. {context_summary} Your feelings are completely valid. Can you tell me more about what's been weighing on your mind?"
            elif any(word in user_message.lower() for word in ["happy", "good", "excited", "great"]):
                return f"It's wonderful to hear the positivity in your message! {context_summary} I'm glad you're feeling good. What's been contributing to these positive feelings?"
            else:
                return f"Thank you for sharing that with me. {context_summary} I'm here to listen and support you. How are you feeling about everything right now?"
        
        elif "coach" in system_prompt.lower():
            if any(word in user_message.lower() for word in ["goal", "want", "achieve", "success"]):
                return f"That's an excellent goal! {context_summary} Let's break this down into actionable steps. What's one specific thing you could do this week to move closer to achieving this?"
            elif any(word in user_message.lower() for word in ["stuck", "confused", "don't know"]):
                return f"I understand that feeling! {context_summary} Sometimes we need to step back and look at things differently. What would success look like to you in this situation?"
            else:
                return f"I love your energy! {context_summary} You've got this! What's the next action you want to take to move forward?"
        
        elif "friend" in system_prompt.lower():
            if any(word in user_message.lower() for word in ["work", "job", "boss"]):
                return f"Oh work stuff! {context_summary} I totally get it - work can be such a rollercoaster sometimes. What's the latest drama there?"
            elif any(word in user_message.lower() for word in ["weekend", "fun", "plans"]):
                return f"Ooh, sounds fun! {context_summary} I'm always up for hearing about good times. What's the plan?"
            else:
                return f"Hey! {context_summary} Thanks for sharing that with me. I'm really interested to hear more - what's going on?"
        
        return f"That's interesting! {context_summary} Tell me more about that."