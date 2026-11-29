import { ArrowRight } from 'lucide-react'
import { InfoIcon, UserIcon } from '../../components/AuthIcons.jsx'
import { FormErrorMessage } from '../../components/FormErrorMessage.jsx'
import { minimumSignupAge } from '../../features/auth/authConstants.js'
import { AuthField } from '../../features/auth/AuthFields.jsx'
import { BirthdayField } from '../../features/auth/BirthdayField.jsx'

export function FinishProfileForm({
  birthDay,
  birthMonth,
  birthYear,
  error,
  firstName,
  invalidField,
  isDisabled,
  isSubmitting,
  lastName,
  onSubmit,
  setBirthDay,
  setBirthMonth,
  setBirthYear,
  setFirstName,
  setLastName,
}) {
  return (
    <form noValidate autoComplete="off" className="auth-form" onSubmit={onSubmit}>
      <div className="auth-two-column">
        <AuthField
          aria-describedby={invalidField === 'firstName' ? 'finish-profile-error' : undefined}
          aria-invalid={invalidField === 'firstName'}
          autoComplete="off"
          disabled={isDisabled}
          icon={<UserIcon />}
          label="First Name"
          onChange={(event) => setFirstName(event.target.value)}
          placeholder="First name"
          required
          value={firstName}
        />
        <AuthField
          aria-describedby={invalidField === 'lastName' ? 'finish-profile-error' : undefined}
          aria-invalid={invalidField === 'lastName'}
          autoComplete="off"
          disabled={isDisabled}
          icon={<UserIcon />}
          label="Last Name"
          onChange={(event) => setLastName(event.target.value)}
          placeholder="Last name"
          required
          value={lastName}
        />
      </div>

      <BirthdayField
        errorId={invalidField === 'birthday' ? 'finish-profile-error' : undefined}
        day={birthDay}
        disabled={isDisabled}
        month={birthMonth}
        onDayChange={setBirthDay}
        onMonthChange={setBirthMonth}
        onYearChange={setBirthYear}
        year={birthYear}
      />

      <p className="auth-inline-note">
        <InfoIcon />
        You must be at least {minimumSignupAge} years old to use Pickup Lane.
      </p>

      <FormErrorMessage id="finish-profile-error">{error}</FormErrorMessage>

      <button
        className="auth-primary-button"
        disabled={isDisabled}
        type="submit"
      >
        <ArrowRight aria-hidden="true" />
        {isSubmitting ? 'Saving...' : 'Continue'}
      </button>
    </form>
  )
}
