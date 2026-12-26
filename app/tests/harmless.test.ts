import { describe, expect, it } from 'vitest';
import { harmless } from '../src/score/harmless';

describe('what may go into the page', () => {
  it('lets the drawing of a score through', () => {
    expect(
      harmless(
        '<svg><style type="text/css">@font-face{src:url(data:font/woff2;base64,d09G) format("woff2");}</style><defs><g id="E0A4"><path d="M0 1"/></g></defs><use href="#E0A4" x="1"/><text>on = a love, « javascript »</text></svg>',
      ),
    ).toBe(true);
  });
  it.each([
    '<svg><image onerror="alert(1)" href="x"/></svg>',
    '<svg><script>alert(1)</script></svg>',
    '<svg><g\nonclick = "alert(1)"/></svg>',
    '<svg><a href="javascript:alert(1)"><text>x</text></a></svg>',
    '<svg><use href="https://example.com/x.svg#a"/></svg>',
    '<svg><foreignObject><p>x</p></foreignObject></svg>',
    '<svg><rect style="fill:url(https://example.com/a)"/></svg>',
  ])('stops %s', (s) => expect(harmless(s)).toBe(false));
});
