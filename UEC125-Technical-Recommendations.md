# UEC125 Technical Recommendations

Based on your clarifications, here are my detailed recommendations for the pending technical decisions:

## 1. File Upload Security & Validation

### Recommended Implementation:
```python
# File validation rules
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'pdf', 'txt'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

# Security measures:
1. File type validation (both extension and MIME type)
2. Virus scanning (using ClamAV or similar free solution)
3. Content sanitization before OCR processing
4. Temporary file cleanup after processing
```

### OCR Processing Pipeline:
1. **Image files**: Use Tesseract OCR (free, open-source)
2. **PDF files**: Extract text using PyPDF2, then OCR for images
3. **TXT files**: Direct text extraction with encoding detection
4. **Output**: Convert to Markdown format for user confirmation

### Storage Strategy:
- **Temporary**: Store uploaded files temporarily during OCR processing
- **Permanent**: Only store the converted Markdown text in database
- **Original files**: Delete after successful OCR conversion to save space

## 2. Email Verification & Password Reset

### Recommended Email Service:
**Option 1: Gmail SMTP (Free)**
```python
# Configuration
SMTP_SERVER = 'smtp.gmail.com'
SMTP_PORT = 587
# Use app-specific password for security
```

**Option 2: SendGrid (Free tier: 100 emails/day)**
- More reliable for production
- Better deliverability rates
- Detailed analytics

### Email Verification Process:
1. User registers → Generate verification token (UUID4)
2. Send verification email with secure link
3. Token expires after 24 hours
4. User clicks link → Account activated
5. Resend option available (max 3 times per hour)

### Password Reset Flow:
1. User requests reset → Generate reset token
2. Send reset email with secure link (expires in 1 hour)
3. User clicks link → Redirect to reset form
4. New password set → Invalidate all existing sessions
5. Send confirmation email about password change

## 3. Privacy Settings for Students

### Recommended Privacy Levels:

#### **Level 1: Open (Default)**
- Parents can view all progress and statistics
- Learning history visible to parents
- Real-time progress notifications

#### **Level 2: Summary Only**
- Parents see weekly/monthly summaries only
- Individual session details hidden
- Achievement notifications only

#### **Level 3: Private**
- No parent access to learning data
- Only emergency notifications (account security)
- Student can share specific achievements manually

### Implementation:
```sql
-- Add to UserSettings table
ALTER TABLE UserSettings ADD COLUMN privacy_level VARCHAR(20) DEFAULT 'open';
ALTER TABLE UserSettings ADD COLUMN parent_notifications BOOLEAN DEFAULT true;
ALTER TABLE UserSettings ADD COLUMN share_detailed_progress BOOLEAN DEFAULT true;
```

## 4. Analytics Solution (Free)

### Recommended: Google Analytics 4 + Custom Dashboard

#### **Google Analytics 4 (Free)**
- **Benefits**: Free, comprehensive, GDPR compliant
- **Track**: Page views, user sessions, goal completions
- **Events**: Question attempts, correct answers, study time
- **Audiences**: Segment by grade level, subject preference

#### **Custom Analytics Dashboard**
```python
# Track custom events
def track_practice_session(user_id, subject, correct_rate, duration):
    # Store in database for custom reporting
    # Also send to GA4 via Measurement Protocol
```

### Key Metrics to Track:
1. **Learning Effectiveness**:
   - Questions attempted per session
   - Accuracy improvement over time
   - Time spent per question type

2. **User Engagement**:
   - Daily/weekly active users
   - Session duration
   - Feature usage (filtering, practice modes)

3. **Content Performance**:
   - Most challenging chapters
   - Question difficulty analysis
   - Popular study paths

### Privacy Compliance:
- Cookie consent banner
- Anonymize IP addresses
- Opt-out functionality
- COPPA compliance (users under 13)

## 5. A/B Testing Recommendations

### Free A/B Testing Solutions:

#### **Option 1: Custom Implementation**
```python
# Simple feature flag system
def get_feature_variant(user_id, feature_name):
    # Hash user_id to ensure consistent experience
    # Return variant A or B based on hash
    
def track_conversion(user_id, feature_name, variant, action):
    # Track conversion events for analysis
```

#### **Option 2: Google Optimize (Free)**
- Visual editor for creating variants
- Integrates with Google Analytics
- Statistical significance testing
- **Note**: Being discontinued in 2023, plan alternatives

### Recommended A/B Tests for MVP:

1. **Onboarding Flow**:
   - Test A: Single-page registration
   - Test B: Multi-step registration with progress bar

2. **Practice Interface**:
   - Test A: Horizontal layout for options
   - Test B: Vertical layout for options

3. **Motivation Features**:
   - Test A: Progress bar with percentages
   - Test B: Progress bar with level system

4. **Question Display**:
   - Test A: All questions on one page
   - Test B: One question per page

### Implementation Strategy:
- Start with 50/50 split
- Minimum 100 users per variant for statistical significance
- Run tests for at least 2 weeks
- Focus on conversion metrics (registration completion, practice session completion)

## 6. Grade Progression System

### Recommended Implementation:

```python
def check_and_update_grade(user):
    """Auto-upgrade user grade based on registration date"""
    registration_date = user.created_at
    current_date = datetime.now()
    
    # Check if it's past September of current year
    if current_date.month >= 9:  # September onwards
        years_passed = current_date.year - registration_date.year
        if registration_date.month < 9:  # Registered before September
            years_passed += 1
    else:  # Before September
        years_passed = current_date.year - registration_date.year
    
    if years_passed > 0:
        current_grade = user.grade
        new_grade = calculate_next_grade(current_grade, years_passed)
        
        if new_grade != current_grade:
            # Send notification to user about grade upgrade
            send_grade_upgrade_notification(user, current_grade, new_grade)
            user.grade = new_grade
            user.save()
```

### Grade Progression Logic:
- **初一上** → **初一下** → **初二上** → **初二下** → **初三上** → **初三下** → **高一上** → etc.
- **Automatic upgrade**: Every September
- **Manual override**: Allow students to update if they skip grades or repeat
- **Notification system**: Inform users about automatic upgrades

## 7. Vercel Deployment Considerations

### Recommended Configuration:

#### **Database Strategy**:
- **Development**: Continue with SQLite
- **Production**: Use Vercel's PostgreSQL addon or external PostgreSQL (Supabase free tier)

#### **File Storage**:
- **Temporary uploads**: Use Vercel's `/tmp` directory (limited to 512MB)
- **Processed content**: Store in database as text
- **Images**: Use Vercel's built-in image optimization

#### **Environment Variables**:
```bash
# Essential for Vercel deployment
DATABASE_URL=postgresql://...
SECRET_KEY=your-secret-key
GOOGLE_CLIENT_ID=...
GOOGLE_CLIENT_SECRET=...
DEEPSEEK_API_KEY=...
SMTP_PASSWORD=...
```

#### **Performance Optimization**:
- Enable Vercel's Edge Functions for faster response times
- Use CDN for static assets (images, CSS, JS)
- Implement caching for frequently accessed data
- Optimize database queries with proper indexing

### Cost Considerations (All Free Tiers):
- **Vercel**: Free tier includes 100GB bandwidth, sufficient for MVP
- **Supabase**: Free PostgreSQL with 500MB storage
- **Google Analytics**: Completely free
- **Tesseract OCR**: Open source, no cost
- **Gmail SMTP**: Free for low volume

## 8. Additional Security Recommendations

### For Student Privacy:
1. **Data minimization**: Only collect necessary information
2. **Anonymization**: Use hashed user IDs for analytics
3. **Consent management**: Clear privacy policy and consent forms
4. **Right to deletion**: Allow users to delete their accounts and data
5. **Audit logging**: Track who accesses what data when

### For Parent-Child Relationships:
1. **Verification process**: Require phone/email verification for parent accounts
2. **Student consent**: Students must approve parent access (for users 13+)
3. **Granular permissions**: Students can choose what parents can see
4. **Audit trail**: Log when parents view student data

This comprehensive approach ensures security, privacy, and compliance while keeping costs minimal for the MVP phase.