import {
  ENVIRONMENT_OPTIONS,
  FORMAT_OPTIONS,
  getLatestScheduleDate,
  getTodayDate,
  GROUP_OPTIONS,
  MAX_SCHEDULE_DAYS_AHEAD,
  SKILL_OPTIONS,
  TIME_OPTIONS,
} from './needASubData.js'
import { NeedASubFormField } from './NeedASubFormField.jsx'

function timeOptionsWithSavedValue(value) {
  if (!/^(?:[01]\d|2[0-3]):[0-5]\d$/.test(value) || TIME_OPTIONS.some(option => option.value === value)) {
    return TIME_OPTIONS
  }

  const label = new Intl.DateTimeFormat('en-US', {
    hour: 'numeric',
    minute: '2-digit',
    timeZone: 'UTC',
  }).format(new Date(`2026-01-01T${value}:00Z`))

  return [...TIME_OPTIONS, { value, label }].sort((a, b) => a.value.localeCompare(b.value))
}

export function NeedASubGameDetailsSection({
  form,
  hideHeading = false,
  isDateLocked,
  isGamePlayerGroupOptionDisabled = () => false,
  onUpdateField,
  onUpdateGamePlayerGroup,
  splitTimeFields = false,
}) {
  const startTimeOptions = timeOptionsWithSavedValue(form.startTime)
  const endTimeOptions = timeOptionsWithSavedValue(form.endTime)

  return (
    <section className="need-sub-form-section">
      {!hideHeading && (
        <div className="need-sub-card-heading">
          <p>Game Details</p>
        </div>
      )}

      <div className="need-sub-game-layout">
        <NeedASubFormField
          className="need-sub-field--date"
          hint={`Up to ${MAX_SCHEDULE_DAYS_AHEAD} days ahead`}
          inputId="need-sub-date"
          label="Date"
        >
          <input
            aria-describedby="need-sub-date-hint"
            disabled={isDateLocked}
            id="need-sub-date"
            max={getLatestScheduleDate(form.timezone)}
            min={getTodayDate(form.timezone)}
            type="date"
            value={form.date}
            onChange={(event) => onUpdateField('date', event.target.value)}
          />
        </NeedASubFormField>

        {splitTimeFields ? (
          <>
            <NeedASubFormField label="Start time" className="need-sub-field--start-time">
              <select
                aria-label="Start time"
                value={form.startTime}
                onChange={(event) => onUpdateField('startTime', event.target.value)}
              >
                {startTimeOptions.map((option) => (
                  <option key={option.value} value={option.value}>{option.label}</option>
                ))}
              </select>
            </NeedASubFormField>
            <NeedASubFormField label="End time" className="need-sub-field--end-time">
              <select
                aria-label="End time"
                value={form.endTime}
                onChange={(event) => onUpdateField('endTime', event.target.value)}
              >
                {endTimeOptions.map((option) => (
                  <option key={option.value} value={option.value}>{option.label}</option>
                ))}
              </select>
            </NeedASubFormField>
          </>
        ) : (
          <div className="need-sub-field need-sub-field--time">
            <span>Time</span>
            <div className="need-sub-time-pair">
              <select
                aria-label="Start time"
                value={form.startTime}
                onChange={(event) => onUpdateField('startTime', event.target.value)}
              >
                {startTimeOptions.map((option) => (
                  <option key={option.value} value={option.value}>{option.label}</option>
                ))}
              </select>
              <select
                aria-label="End time"
                value={form.endTime}
                onChange={(event) => onUpdateField('endTime', event.target.value)}
              >
                {endTimeOptions.map((option) => (
                  <option key={option.value} value={option.value}>{option.label}</option>
                ))}
              </select>
            </div>
          </div>
        )}

        <NeedASubFormField label="Format" className="need-sub-field--format">
          <select
            value={form.formatLabel}
            onChange={(event) => onUpdateField('formatLabel', event.target.value)}
          >
            <option value="">Select</option>
            {FORMAT_OPTIONS.map((format) => (
              <option key={format} value={format}>{format}</option>
            ))}
          </select>
        </NeedASubFormField>
        <NeedASubFormField label="Indoor/Outdoor" className="need-sub-field--environment">
          <select
            required
            value={form.environment}
            onChange={(event) => onUpdateField('environment', event.target.value)}
          >
            <option value="">Select</option>
            {ENVIRONMENT_OPTIONS.map((option) => (
              <option key={option.value} value={option.value}>{option.label}</option>
            ))}
          </select>
        </NeedASubFormField>
        <NeedASubFormField label="Skill level" className="need-sub-field--skill">
          <select
            value={form.skillLevel}
            onChange={(event) => onUpdateField('skillLevel', event.target.value)}
          >
            <option value="">Select</option>
            {SKILL_OPTIONS.map((skill) => (
              <option key={skill.value} value={skill.value}>{skill.label}</option>
            ))}
          </select>
        </NeedASubFormField>
        <NeedASubFormField label="Player group" className="need-sub-field--group">
          <select
            value={form.gamePlayerGroup}
            onChange={(event) => onUpdateGamePlayerGroup(event.target.value)}
          >
            <option value="">Select</option>
            {GROUP_OPTIONS.map((group) => (
              <option
                disabled={isGamePlayerGroupOptionDisabled(group.value)}
                key={group.value}
                value={group.value}
              >
                {group.label}
              </option>
            ))}
          </select>
        </NeedASubFormField>
      </div>
    </section>
  )
}
