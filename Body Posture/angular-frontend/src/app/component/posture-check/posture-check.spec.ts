import { ComponentFixture, TestBed } from '@angular/core/testing';

import { PostureCheck } from './posture-check';

describe('PostureCheck', () => {
  let component: PostureCheck;
  let fixture: ComponentFixture<PostureCheck>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [PostureCheck]
    })
    .compileComponents();

    fixture = TestBed.createComponent(PostureCheck);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
