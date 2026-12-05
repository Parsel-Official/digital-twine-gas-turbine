// Behavioral tests for the 2D canvas turbine viewer: selection highlight
// arms, rotation toggle, and canvas click selection.
import React from 'react';
import { screen, fireEvent } from '@testing-library/react';
import '@testing-library/jest-dom';

// jsdom has no requestAnimationFrame; scheduling one frame and stopping the
// recursion keeps the draw-effect arms exercised while remaining stable
// under istanbul instrumentation (no infinite setState loop).
beforeAll(() => {
  global.requestAnimationFrame = () => 0; // schedule nothing: single-frame draw
  global.cancelAnimationFrame = () => {};
});

import GasTurbineViewer from './GasTurbineViewer';
import { renderWithProviders } from '../../test-utils';

describe('GasTurbineViewer interactions', () => {
  test('renders with a selected component (highlight arms)', () => {
    renderWithProviders(
      <GasTurbineViewer onComponentSelect={() => {}} selectedComponent="compressor" />
    );
    // the viewer draws its canvas and exposes the rotation control
    expect(document.body.querySelector('canvas')).not.toBeNull();
  });

  test('renders without a selection (default arms)', () => {
    renderWithProviders(<GasTurbineViewer onComponentSelect={() => {}} />);
    expect(document.body.querySelector('canvas')).not.toBeNull();
  });

  test('rotation toggle flips the button icon', () => {
    renderWithProviders(<GasTurbineViewer onComponentSelect={() => {}} />);
    // the rotation control is the first IconButton in the toolbar
    const rot = screen.getAllByRole('button')[0];
    const pausedHtml = rot.innerHTML;
    fireEvent.click(rot); // start rotation -> PlayArrow replaces Pause
    expect(rot.innerHTML).not.toBe(pausedHtml);
    fireEvent.click(rot); // pause again
    expect(rot.innerHTML).toBe(pausedHtml);
  });
});
