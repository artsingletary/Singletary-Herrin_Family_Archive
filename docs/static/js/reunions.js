// --------------------------------------------------
// Family Reunion Date and Countdown
// --------------------------------------------------

const DAYS_IN_WEEK = 7;
const MILLISECONDS_PER_DAY = 86400000;

const weekdays = [
    "Sunday",
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday"
];


// Get today's calendar date in the reunion's time zone.

function getTodayInTimezone(timezone) {
    const formatter = new Intl.DateTimeFormat("en-US", {
        timeZone: timezone,
        year: "numeric",
        month: "numeric",
        day: "numeric"
    });

    const parts = formatter.formatToParts(new Date());

    const values = {};

    for (const part of parts) {
        values[part.type] = part.value;
    }

    return new Date(Date.UTC(
        Number(values.year),
        Number(values.month) - 1,
        Number(values.day)
    ));
}

// Calculate a recurring annual reunion date.

function getAnnualReunionDate(year, month, weekday, occurrence) {
    const firstDay = new Date(Date.UTC(year, month - 1, 1));

    const targetWeekday = weekdays.indexOf(weekday);

    const offset = (
        targetWeekday - firstDay.getUTCDay() + DAYS_IN_WEEK
    ) % DAYS_IN_WEEK;

    const day = 1 + offset + ((occurrence - 1) * DAYS_IN_WEEK);

    return new Date(Date.UTC(year, month - 1, day));
}

// Find the next reunion date.
// Honor a manually specified date before using the annual schedule.

function getNextReunionDate(
    today,
    month,
    weekday,
    occurrence,
    recordedDate
) {
    let year = today.getUTCFullYear();

    if (recordedDate && /^\d{4}-\d{2}-\d{2}$/.test(recordedDate)) {
        const scheduledDate = new Date(
            recordedDate + "T00:00:00Z"
        );

        if (
            !Number.isNaN(scheduledDate.getTime()) &&
            scheduledDate.toISOString().slice(0, 10) === recordedDate
        ) {
            if (scheduledDate >= today) {
                return scheduledDate;
            }

            year = Math.max(
                year,
                scheduledDate.getUTCFullYear() + 1
            );
        }
    }

    let reunionDate = getAnnualReunionDate(
        year,
        month,
        weekday,
        occurrence
    );

    if (reunionDate < today) {
        reunionDate = getAnnualReunionDate(
            year + 1,
            month,
            weekday,
            occurrence
        );
    }

    return reunionDate;
}

// Update the reunion date and countdown.

function updateReunionCountdowns() {
    const countdowns = document.querySelectorAll(".reunion-countdown");

    countdowns.forEach(countdown => {
        const month = Number(countdown.dataset.month);
        const weekday = countdown.dataset.weekday;
        const occurrence = Number(countdown.dataset.occurrence);
        const timezone = countdown.dataset.timezone;

        const today = getTodayInTimezone(timezone);

        const reunionPage = countdown.closest(".reunion-page");

        const dateElement = reunionPage.querySelector(
            ".reunion-event-date"
        );

        const reunionDate = getNextReunionDate(
            today,
            month,
            weekday,
            occurrence,
            dateElement.dataset.reunionDate
        );

        const daysRemaining = Math.round(
            (reunionDate - today) / MILLISECONDS_PER_DAY
        );

        const daysElement = countdown.querySelector(
            ".reunion-countdown-days"
        );

        const labelElement = countdown.querySelector(
            "span:last-child"
        );

        const formattedDate = reunionDate.toLocaleDateString("en-US", {
            weekday: "long",
            month: "long",
            day: "numeric",
            year: "numeric",
            timeZone: "UTC"
        });

        dateElement.textContent = formattedDate;

        const nextDate = reunionDate.toISOString().slice(0, 10);
        const recordedDate = dateElement.dataset.reunionDate;

        // Hide outdated event-specific information.

        reunionPage.querySelectorAll(".reunion-year-details")
            .forEach(section => {
                section.hidden = nextDate !== recordedDate;
            });

        reunionPage.querySelectorAll(".reunion-future-details")
            .forEach(section => {
                section.hidden = nextDate === recordedDate;
            });

        if (daysRemaining === 0) {
            daysElement.textContent = "Today!";
            labelElement.textContent = "Happy Family Reunion Day!";
        } else {
            daysElement.textContent = daysRemaining;

            labelElement.textContent = daysRemaining === 1
                ? "Day Until Our Next Reunion"
                : "Days Until Our Next Reunion";
        }
    });
}


// Initialize when the page loads.

document.addEventListener("DOMContentLoaded", () => {
    updateReunionCountdowns();

    // Refresh once per minute while the page remains open.
    setInterval(updateReunionCountdowns, 60000);
});