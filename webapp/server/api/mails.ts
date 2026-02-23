import { sub } from 'date-fns'

// Daten EINMAL beim Server-Start berechnen
const NOW = new Date()

const mails = [{
  id: 1,
  from: {
    name: 'Alex Smith',
    email: 'alex.smith@example.com',
    avatar: {
      src: 'https://i.pravatar.cc/128?u=1'
    }
  },
  subject: 'Meeting Schedule: Q1 Marketing Strategy Review',
  body: `Dear Team,

I hope this email finds you well. Just a quick reminder about our Q1 Marketing Strategy meeting scheduled for tomorrow at 10 AM EST in Conference Room A.

Agenda:
- Q4 Performance Review
- New Campaign Proposals
- Budget Allocation for Q2
- Team Resource Planning

Please come prepared with your department updates. I've attached the preliminary deck for your review.

Best regards,
Alex Smith
Senior Marketing Director
Tel: (555) 123-4567`,
  date: NOW.toISOString()
}, {
  id: 2,
  unread: true,
  from: {
    name: 'Jordan Brown',
    email: 'jordan.brown@example.com',
    avatar: {
      src: 'https://i.pravatar.cc/128?u=2'
    }
  },
  subject: 'RE: Project Phoenix - Sprint 3 Update',
  body: `Hi team,

Quick update on Sprint 3 deliverables:

✅ User authentication module completed
🏗️ Payment integration at 80%
⏳ API documentation pending review

Key metrics:
- Code coverage: 94%
- Sprint velocity: 45 points
- Bug resolution rate: 98%

Please review the attached report for detailed analysis. Let's discuss any blockers in tomorrow's stand-up.

Regards,
Jordan

--
Jordan Brown
Lead Developer | Tech Solutions
Mobile: +1 (555) 234-5678`,
  date: sub(NOW, { minutes: 7 }).toISOString()
}, {
  id: 3,
  unread: true,
  from: {
    name: 'Taylor Green',
    email: 'taylor.green@example.com',
    avatar: {
      src: 'https://i.pravatar.cc/128?u=3'
    }
  },
  subject: 'Lunch Plans',
  body: `Hi there!

I was wondering if you'd like to grab lunch this Friday? There's this amazing new Mexican restaurant downtown called "La Casa" that I've been wanting to try. They're known for their authentic tacos and house-made guacamole.

Would 12:30 PM work for you? It would be great to catch up and discuss the upcoming team building event while we're there.

Let me know what you think!

Best,
Taylor`,
  date: sub(NOW, { hours: 3 }).toISOString()
}, {
  id: 4,
  from: {
    name: 'Morgan White',
    email: 'morgan.white@example.com',
    avatar: {
      src: 'https://i.pravatar.cc/128?u=4'
    }
  },
  subject: 'New Proposal: Project Horizon',
  body: `Hi team,

I've just uploaded the comprehensive proposal for Project Horizon to our shared drive.

I'm particularly excited about our innovative approach to the user engagement component.

Could you please review and provide feedback by EOD Friday?

Thanks in advance,

Morgan White
Senior Project Manager
Tel: (555) 234-5678`,
  date: sub(NOW, { days: 1 }).toISOString()
}, {
  id: 5,
  from: {
    name: 'Casey Gray',
    email: 'casey.gray@example.com'
  },
  subject: 'Updated: San Francisco Conference Trip Itinerary',
  body: `Dear [Name],

Please find your confirmed travel itinerary below:

FLIGHT DETAILS:
Outbound: AA 1234
Date: March 15, 2024
DEP: JFK 09:30 AM
ARR: SFO 12:45 PM

HOTEL:
Marriott San Francisco
Check-in: March 15
Check-out: March 18
Confirmation #: MR123456

Please let me know if you need any modifications.

Best regards,
Casey Gray
Travel Coordinator
Office: (555) 345-6789`,
  date: sub(NOW, { days: 1 }).toISOString()
}, {
  id: 6,
  from: {
    name: 'Jamie Johnson',
    email: 'jamie.johnson@example.com'
  },
  subject: 'Q1 2024 Financial Performance Review',
  body: `Dear Leadership Team,

Please find attached our Q1 2024 financial analysis report.

I've scheduled a detailed review for Thursday at 2 PM EST. Calendar invite to follow.

Best regards,
Jamie Johnson
Chief Financial Officer
Ext: 4567`,
  date: sub(NOW, { days: 2 }).toISOString()
}, {
  id: 7,
  from: {
    name: 'Riley Davis',
    email: 'riley.davis@example.com',
    avatar: {
      src: 'https://i.pravatar.cc/128?u=7'
    }
  },
  subject: '[Mandatory] New DevOps Tools Training Session',
  body: `Hello Development Team,

This is a reminder about next week's mandatory training session on our updated DevOps toolkit.

📅 Date: Tuesday, March 19
⏰ Time: 10:00 AM - 12:30 PM EST
📍 Location: Virtual (Zoom link below)

Zoom Link: https://zoom.us/j/123456789
Password: DevOps2024

--
Riley Davis
DevOps Lead
Technical Operations
M: (555) 777-8888`,
  date: sub(NOW, { days: 2 }).toISOString()
}, {
  id: 8,
  unread: true,
  from: {
    name: 'Kelly Wilson',
    email: 'kelly.wilson@example.com',
    avatar: {
      src: 'https://i.pravatar.cc/128?u=8'
    }
  },
  subject: '🎉 Happy Birthday!',
  body: `Dear [Name],

On behalf of the entire team, wishing you a fantastic birthday! 🎂

We've organized a small celebration in the break room at 3 PM today.

Best wishes,
Kelly & The HR Team

--
Kelly Wilson
HR Director
Human Resources Department
Tel: (555) 999-0000`,
  date: sub(NOW, { days: 2 }).toISOString()
}]

// Freeze um versehentliche Mutationen zu verhindern
Object.freeze(mails)

export default eventHandler(() => {
  // Gibt eine gefrorene Referenz zurück, keine Kopie
  return mails
})