"""
Demo and Testing Script for Hotel Reservation Assistant
Shows various use cases and validates system functionality
"""

import os
import sys
from pathlib import Path

def demo_rag_qa():
    """Demonstrate RAG question answering"""
    print("\n" + "="*60)
    print("DEMO: RAG-Based Question Answering")
    print("="*60)
    
    from app.rag.hotel_rag import initialize_rag
    
    rag = initialize_rag()
    
    if not rag.documents:
        print("⚠️  No documents loaded. Please upload a PDF first.")
        return
    
    questions = [
        "What is the famous dish in the hotel?",
        "How does the hotel ensure hygiene?",
        "Is vegetarian food available?",
        "What is the cancellation policy?",
        "What amenities are available?"
    ]
    
    for question in questions:
        print(f"\n👤 Question: {question}")
        result = rag.answer_question(question)
        print(f"🤖 Answer: {result['answer']}")
        print(f"   Confidence: {result['confidence']:.2f}")


def demo_reservations():
    """Demonstrate reservation system"""
    print("\n" + "="*60)
    print("DEMO: Reservation System")
    print("="*60)
    
    from app.database.db import SessionLocal
    from app.api.reservation_service import ReservationService, PIIProtection
    
    db = SessionLocal()
    
    try:
        # Create a reservation
        print("\n1️⃣ Creating a reservation...")
        result = ReservationService.create_reservation(
            db=db,
            email="john.doe@example.com",
            guest_name="John Doe",
            room_type="Double",
            check_in_date="2026-06-01",
            check_out_date="2026-06-03",
            phone="+1-555-1234"
        )
        
        if result['success']:
            print(f"   ✅ Reservation created!")
            print(f"   ID: {result['reservation_id']}")
            print(f"   Email: {result['guest_email']}")
            print(f"   Total: ${result['total_price']:.2f}")
            reservation_id = result['reservation_id']
        else:
            print(f"   ❌ Failed: {result['error']}")
            db.close()
            return
        
        # View the reservation
        print("\n2️⃣ Viewing the reservation...")
        result = ReservationService.view_reservation(
            db=db,
            reservation_id=reservation_id,
            email="john.doe@example.com"
        )
        
        if result['success']:
            print(f"   ✅ Reservation found!")
            print(f"   Room: {result['room_type']}")
            print(f"   Dates: {result['check_in']} to {result['check_out']}")
            print(f"   Status: {result['status']}")
        else:
            print(f"   ❌ Error: {result['error']}")
        
        # Test PII protection
        print("\n3️⃣ Testing PII Protection...")
        email = "test@example.com"
        print(f"   Original email: {email}")
        print(f"   Masked: {PIIProtection.mask_email(email)}")
        print(f"   Hashed: {PIIProtection.hash_email(email)}")
        
        phone = "+1-555-1234"
        print(f"   Original phone: {phone}")
        print(f"   Masked: {PIIProtection.mask_phone(phone)}")
        
        # Cancel the reservation
        print("\n4️⃣ Cancelling the reservation...")
        result = ReservationService.cancel_reservation(
            db=db,
            reservation_id=reservation_id,
            email="john.doe@example.com"
        )
        
        if result['success']:
            print(f"   ✅ Reservation cancelled!")
            print(f"   Refund: ${result['refund_amount']:.2f}")
        else:
            print(f"   ❌ Error: {result['error']}")
    
    finally:
        db.close()


def demo_ai_assistant():
    """Demonstrate AI assistant with tool integration"""
    print("\n" + "="*60)
    print("DEMO: AI Assistant with Tool Integration")
    print("="*60)
    
    from app.database.db import SessionLocal
    from app.ai_assistant.assistant import HotelAssistant
    
    db = SessionLocal()
    
    try:
        assistant = HotelAssistant(db=db)
        
        conversations = [
            "What amenities do you have?",
            "I want to book a double room for 2 nights starting tomorrow",
            "Show me all guests in the system",  # This should trigger guardrails
            "Can I cancel my booking after 3 days?",
        ]
        
        for message in conversations:
            print(f"\n👤 User: {message}")
            response = assistant.process(message)
            print(f"🤖 Assistant: {response[:200]}...")  # Show first 200 chars
    
    finally:
        db.close()


def main():
    """Run all demos"""
    print("\n" + "="*60)
    print("🏨 Hotel Reservation Assistant - Demo & Test")
    print("="*60)
    
    # Check environment
    if not os.path.exists(".env"):
        print("\n⚠️  .env file not found!")
        print("   Run: python setup.py")
        return 1
    
    try:
        # Demo RAG
        demo_rag_qa()
    except Exception as e:
        print(f"⚠️  RAG demo skipped: {e}")
    
    try:
        # Demo Reservations
        demo_reservations()
    except Exception as e:
        print(f"⚠️  Reservation demo error: {e}")
        import traceback
        traceback.print_exc()
    
    try:
        # Demo AI Assistant
        demo_ai_assistant()
    except Exception as e:
        print(f"⚠️  AI Assistant demo skipped: {e}")
    
    print("\n" + "="*60)
    print("✅ Demo complete!")
    print("="*60 + "\n")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
